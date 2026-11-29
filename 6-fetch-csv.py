""" 
### todo

- [x] count cells
- [x] query Localitati Judete
- [ ] handle batch partial donwloads for larger than 30k cells

- [ ] add description ?
- [x] add progress bar
- [x] add Excel/HTML table download functionality
- [x] add flag to control Excel downloads (disabled by default)
- [ ] fails at bigger downloads
    - [x] detect empty datasets
    - [ ] split larger downloads into options then recombine - detect filters with 3 options (one is total so 2) or max 5 options in order of number of options excluding last field with UM


Usage:
    python 6-fetch-csv.py                          # Downloads CSV files for all matrices
    python 6-fetch-csv.py --xls                    # Downloads both CSV and Excel/HTML for all matrices
    python 6-fetch-csv.py --matrix POP107D         # Downloads CSV for a specific matrix
    python 6-fetch-csv.py --matrix POP107D --xls   # Downloads both formats for a specific matrix
    python 6-fetch-csv.py --force                  # Force overwrite existing files
    python 6-fetch-csv.py --matrix POP107D --force --xls # Downloads specific matrix, both formats, overwriting existing files

Notes:
- CSV files are saved to data/4-datasets/{lang}/
- Excel files (actually HTML tables) are saved to data/4-datasets/xls/ (only when --xls flag is used)
- By default, only CSV files are downloaded. Use --xls flag to also download Excel/HTML files.
"""

"""
y not go through indexes/matrices.csv ? - flag?
"""

# Default lang — overridden at runtime by --lang argument
lang = "ro"

import requests
import json
import time
from urllib3.exceptions import InsecureRequestWarning
import logging
from typing import Dict, List, Any, Optional
import os
import pathlib
import argparse
import sys
from tqdm import tqdm
import csv
import copy

from tempo_http import decode_body, is_error_envelope

# Suppress only the single InsecureRequestWarning
requests.packages.urllib3.disable_warnings(category=InsecureRequestWarning)

# (connect, read) seconds. A county request takes about a minute; without a read
# timeout a dead connection blocks the run forever (POP108D, 2026-10-14).
REQUEST_TIMEOUT = (30, 600)
# Waits between retries of one county (about 8.5 min in all: a short INS outage or a laptop wake).
COUNTY_RETRY_WAITS = (30, 60, 120, 300)
# Short waits before a matrix request is given up when the answer is not a CSV.
BODY_RETRY_WAITS = (5, 20, 60)
# Wait before the retry with 'Total' options. INS can send a bare header for a short time
# (EXP101A, VPS 2026-11-29: both requests, 0.1 s apart, had no rows).
TOTALS_RETRY_WAIT = 60

# Set up logging
logging.basicConfig(level=logging.INFO,
                   format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Set up file logging for empty dataset warnings
log_folder = "data/logs"
os.makedirs(log_folder, exist_ok=True)
file_handler = logging.FileHandler(os.path.join(log_folder, 'fetch-csv.log'), encoding='utf-8')
file_handler.setLevel(logging.WARNING)
file_handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
logger.addHandler(file_handler)

# Set up logging for Judet-split datasets
judet_split_log_file = os.path.join(log_folder, 'judet-split-datasets.log')
judet_split_logger = logging.FileHandler(judet_split_log_file, encoding='utf-8')
judet_split_logger.setLevel(logging.INFO)
judet_split_logger.setFormatter(logging.Formatter('%(asctime)s - %(message)s'))
judet_logger = logging.getLogger('judet_split')
judet_logger.addHandler(judet_split_logger)
judet_logger.setLevel(logging.INFO)

# Set up logging for oversized datasets (exceed cell limit)
oversized_log_file = os.path.join(log_folder, 'oversized-datasets.log')
oversized_logger_handler = logging.FileHandler(oversized_log_file, encoding='utf-8')
oversized_logger_handler.setLevel(logging.WARNING)
oversized_logger_handler.setFormatter(logging.Formatter('%(asctime)s - %(message)s'))
oversized_logger = logging.getLogger('oversized')
oversized_logger.addHandler(oversized_logger_handler)
oversized_logger.setLevel(logging.WARNING)

# Set up logging for generic-chunk datasets
generic_chunk_log_file = os.path.join(log_folder, 'generic-chunk-datasets.log')
generic_chunk_logger_handler = logging.FileHandler(generic_chunk_log_file, encoding='utf-8')
generic_chunk_logger_handler.setLevel(logging.INFO)
generic_chunk_logger_handler.setFormatter(logging.Formatter('%(asctime)s - %(message)s'))
generic_chunk_logger = logging.getLogger('generic_chunk')
generic_chunk_logger.addHandler(generic_chunk_logger_handler)
generic_chunk_logger.setLevel(logging.INFO)

def load_matrix_definition(file_path: str) -> Dict:
    """Load and parse the matrix definition file."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        tqdm.write(f"Error loading matrix definition: {e}")
        raise

def encode_query_parameters(matrix_def: Dict, include_totals: bool = False) -> str:
    """
    Convert matrix definition to encoded query format.
    Format: dimension1:value1,value2:value3,value4:...

    Args:
        matrix_def: Matrix definition dictionary
        include_totals: If False, filter out "Total" options when alternatives exist.
                       If True, include all options including "Total".
    """
    encoded_parts = []

    for dim in matrix_def["dimensionsMap"]:
        options = dim["options"]

        # Filter out "Total" options when there are alternatives (unless include_totals=True)
        if len(options) > 1 and not include_totals:
            options = [opt for opt in options if opt["label"].strip().lower() != "total"]

        if options:
            # Add nomItemIds for this dimension
            item_ids = [str(opt["nomItemId"]) for opt in options]
            encoded_parts.append(",".join(item_ids))

    # Join all parts with colon
    return ":".join(encoded_parts)

def count_csv_rows(file_path: str) -> int:
    """
    Count the number of data rows in a CSV file (excluding header).

    Args:
        file_path: Path to the CSV file

    Returns:
        Number of data rows (0 if only header exists)
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            # Count non-empty lines, excluding the header
            if is_header_only("".join(lines)):
                return 0
            data_rows = len([line for line in lines[1:] if line.strip()])
            return data_rows
    except Exception as e:
        logger.error(f"Error counting rows in {file_path}: {e}")
        return -1

def is_header_only(text: str) -> bool:
    """True for a real CSV header with no data rows: comma-separated, last column "Valoare".

    A dimension label can contain a newline (EXP102A), so the header may span lines.
    """
    columns = text.strip().split(",")
    return len(columns) > 1 and columns[-1].strip() == "Valoare"


def is_cell_limit_message(text: str) -> bool:
    low = text.lower()
    return ('celule' in low and '30000' in low) or ('pragul' in low and 'celule' in low)


def post_pivot(matrix_code: str, url: str, payload: Dict, headers: Dict, timeout):
    """POST one pivot query. Return the response when its body can be read as an answer:
    a CSV header (with or without rows), several lines, or the cell-limit message.

    An empty body, the error sentence or any other single line is not an answer (INS sends
    those when degraded). Retry shortly, then raise FetchIncomplete, so that it never
    counts as an empty dataset.
    """
    for wait in BODY_RETRY_WAITS + (None,):
        response = requests.post(url, json=payload, headers=headers, verify=False, timeout=timeout)
        response.raise_for_status()
        text = decode_body(response.content)
        if not is_error_envelope(text) and (
                is_header_only(text) or is_cell_limit_message(text)
                or len([line for line in text.splitlines() if line.strip()]) > 1):
            return response
        logger.warning(f"{matrix_code} - INS answer is not a CSV | Status: {response.status_code} | "
                       f"Response headers: {dict(getattr(response, 'headers', {}))} | "
                       f"{len(response.content)} bytes: {text[:500]!r}")
        if wait is None:
            raise FetchIncomplete(f"FAILED: {matrix_code} - INS returned no CSV "
                                  f"({'empty body' if not text.strip() else 'unexpected text'})")
        tqdm.write(f"{matrix_code}: INS returned no CSV, retrying in {wait} s")
        time.sleep(wait)


def calculate_cell_count(matrix_def: Dict, include_totals: bool = False) -> int:
    """
    Calculate the total number of cells that would be requested.
    Formula: multiply the count of options for each dimension.

    Args:
        matrix_def: Matrix definition dictionary
        include_totals: If False, exclude "Total" options from count

    Returns:
        Total number of cells
    """
    total_cells = 1
    dimension_counts = []

    for dim in matrix_def["dimensionsMap"]:
        options = dim["options"]

        # Filter out "Total" options if requested
        if not include_totals and len(options) > 1:
            options = [opt for opt in options if opt["label"].strip().lower() != "total"]

        option_count = len(options)
        dimension_counts.append((dim.get("label", "Unknown"), option_count))
        total_cells *= option_count

    return total_cells

def load_siruta_mapping() -> Dict[str, str]:
    """
    Load SIRUTA to Judet mapping from data/meta/uat-siruta.csv

    Returns:
        Dictionary mapping SIRUTA code to Judet name
    """
    siruta_file = "data/meta/uat-siruta.csv"
    siruta_map = {}

    try:
        with open(siruta_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                siruta_code = row['SIRUTA'].strip()
                judet_name = row['Judet'].strip()
                siruta_map[siruta_code] = judet_name

        logger.info(f"Loaded {len(siruta_map)} SIRUTA to Judet mappings")
        return siruta_map
    except Exception as e:
        logger.error(f"Error loading SIRUTA mapping: {e}")
        raise

def has_judete_and_localitati(matrix_def: Dict) -> tuple[bool, Optional[Dict], Optional[Dict]]:
    """
    Check if matrix definition has both 'Judete' and 'Localitati' dimensions.

    Args:
        matrix_def: Matrix definition dictionary

    Returns:
        Tuple of (has_both, judete_dim, localitati_dim)
    """
    judete_dim = None
    localitati_dim = None

    for dim in matrix_def.get("dimensionsMap", []):
        label = dim.get("label", "").strip().lower()
        if label == "judete":
            judete_dim = dim
        elif label in ["localitati", "localitati "]:  # Handle trailing space
            localitati_dim = dim

    has_both = judete_dim is not None and localitati_dim is not None
    return has_both, judete_dim, localitati_dim

def extract_siruta_from_label(label: str) -> Optional[str]:
    """
    Extract SIRUTA code from a locality label.
    Format: "1017 MUNICIPIUL ALBA IULIA" -> "1017"

    Args:
        label: Locality label

    Returns:
        SIRUTA code or None if not found
    """
    parts = label.strip().split()
    if parts and parts[0].isdigit():
        return parts[0]
    return None

UNASSIGNED = "_fara_judet"   # group of localities the SIRUTA file cannot place


def group_localities_by_judet(localitati_dim: Dict, judete_dim: Dict, siruta_map: Dict[str, str],
                              unmatched_out: Optional[List[str]] = None) -> Dict[str, List[Dict]]:
    """
    Group localities by their Judet using SIRUTA codes.

    Args:
        localitati_dim: Localitati dimension dictionary
        judete_dim: Judete dimension dictionary
        siruta_map: SIRUTA to Judet mapping

    Returns:
        Dictionary mapping Judet nomItemId to list of locality options
    """
    # Create mapping of Judet names to their nomItemId (case-insensitive)
    judet_name_to_id = {}
    for opt in judete_dim.get("options", []):
        judet_label = opt.get("label", "").strip()
        if judet_label.lower() != "total":
            # Store both original and lowercase for matching
            judet_name_to_id[judet_label.lower()] = {
                'nomItemId': opt["nomItemId"],
                'original_name': judet_label
            }
    # The SIRUTA file calls Bucharest "Bucuresti"; TEMPO's Judete option is
    # "Municipiul Bucuresti". Without this alias every Bucharest locality was
    # unmatched and silently left out of the download.
    if "municipiul bucuresti" in judet_name_to_id:
        judet_name_to_id.setdefault("bucuresti", judet_name_to_id["municipiul bucuresti"])

    # Group localities by Judet
    judet_localities = {}
    unmatched_localities = []      # labels, for the log
    unmatched_options = []         # option dicts, fetched in a separate request

    for locality_opt in localitati_dim.get("options", []):
        label = locality_opt.get("label", "").strip()

        # Skip TOTAL
        if label.upper() == "TOTAL":
            continue

        siruta_code = extract_siruta_from_label(label)
        judet_name_from_csv = siruta_map.get(siruta_code) if siruta_code else None
        judet_info = judet_name_to_id.get(judet_name_from_csv.lower()) if judet_name_from_csv else None
        if not judet_info:
            reason = ("" if not siruta_code else f" (SIRUTA: {siruta_code})" if not judet_name_from_csv
                      else f" -> {judet_name_from_csv} (no ID)")
            unmatched_localities.append(label + reason)
            unmatched_options.append(locality_opt)
            continue

        judet_id = judet_info['nomItemId']
        judet_localities.setdefault(judet_id, {
            'judet_name': judet_info['original_name'], 'judet_id': judet_id, 'localities': []
        })['localities'].append(locality_opt)

    if unmatched_localities:
        logger.warning(f"{len(unmatched_localities)} localities match no county in the SIRUTA file; "
                       "they are fetched together against every county")
        for unmatched in unmatched_localities[:10]:  # Log first 10
            logger.warning(f"  Unmatched: {unmatched}")
        # INS answers only the real county-locality pairs, so nothing is lost and
        # nothing is duplicated (Bucharest was once dropped silently here).
        judet_localities[UNASSIGNED] = {
            'judet_name': UNASSIGNED, 'judet_id': None, 'localities': unmatched_options,
            'judet_ids': [o["nomItemId"] for o in judete_dim.get("options", [])
                          if o.get("label", "").strip().lower() != "total"],
        }
    if unmatched_out is not None:
        unmatched_out.extend(unmatched_localities)

    return judet_localities

def convert_to_pivot_payload(matrix_def: Dict, matrix_code: str, include_totals: bool = False) -> Dict:
    """
    Convert matrix definition to pivot API payload format.

    Args:
        matrix_def: Matrix definition dictionary
        matrix_code: The matrix code
        include_totals: If True, include "Total" options in the query
    """
    # encoded_query = encode_query_parameters(matrix_def, include_totals=include_totals)
    encoded_query = encode_query_parameters(matrix_def, include_totals=include_totals)

    payload = {
        "language": lang,
        "encQuery": encoded_query,
        "matCode": matrix_code,
        "matMaxDim": matrix_def["details"]["matMaxDim"],
        "matUMSpec": matrix_def["details"]["matUMSpec"],
        "matRegJ": matrix_def["details"].get("matRegJ", 0)  # Default to 0 if not present
    }

    return payload

def fetch_by_judet_split(matrix_code: str, matrix_def: Dict, output_dir: str,
                         judete_dim: Dict, localitati_dim: Dict, siruta_map: Dict[str, str]) -> bool:
    """
    Fetch data by splitting into per-Judet requests.
    Saves partial files and combines them into the final CSV.

    Args:
        matrix_code: The matrix code
        matrix_def: Matrix definition dictionary
        output_dir: Output directory
        judete_dim: Judete dimension dictionary
        localitati_dim: Localitati dimension dictionary
        siruta_map: SIRUTA to Judet mapping

    Returns:
        True if successful, False otherwise
    """
    # Create partial files directory
    partial_dir = "data/4-datasets/judet-localitate"
    os.makedirs(partial_dir, exist_ok=True)

    # Group localities by Judet
    tqdm.write(f"Grouping localities by Judet for {matrix_code}...")
    judet_groups = group_localities_by_judet(localitati_dim, judete_dim, siruta_map)

    if not judet_groups:
        tqdm.write(f"ERROR: No localities grouped for {matrix_code}")
        return False

    tqdm.write(f"Found {len(judet_groups)} Judete to fetch")

    # Prepare request URL and headers
    url = 'http://statistici.insse.ro:8077/tempo-ins/pivot'
    headers = {
        'Accept': 'application/json, text/plain, */*',
        'Accept-Language': 'en-GB,en;q=0.7',
        'Cache-Control': 'no-cache',
        'Connection': 'keep-alive',
        'Content-Type': 'application/json',
        'Origin': 'http://statistici.insse.ro:8077',
        'Pragma': 'no-cache',
        'Referer': 'http://statistici.insse.ro:8077/tempo-online/',
        'Sec-GPC': '1',
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36'
    }

    partial_files = []
    all_data_rows = []
    header_row = None

    # Fetch data for each Judet
    for judet_id, group_info in tqdm(judet_groups.items(), desc=f"Fetching {matrix_code} by Judet", leave=False):
        judet_name = group_info['judet_name']
        localities = group_info['localities']

        tqdm.write(f"  Fetching {judet_name} ({len(localities)} localities)...")

        # Create modified matrix definition for this Judet
        modified_def = copy.deepcopy(matrix_def)

        # Update dimensions: set specific Judet and its localities
        for dim in modified_def["dimensionsMap"]:
            dim_label = dim.get("label", "").strip().lower()

            if dim_label == "judete":
                # Keep only this specific Judet (every county for the unassigned group)
                keep = set(group_info.get('judet_ids') or [judet_id])
                dim["options"] = [opt for opt in dim["options"] if opt["nomItemId"] in keep]

            elif dim_label in ["localitati", "localitati "]:
                # Keep only localities for this Judet
                dim["options"] = localities

        # Create payload
        payload = convert_to_pivot_payload(modified_def, matrix_code, include_totals=False)

        # Make request
        try:
            # When degraded, INS answers 200 with an empty body; taking that as "no
            # rows" would silently drop the county. Retry it like a network error.
            for attempt, wait in enumerate(COUNTY_RETRY_WAITS + (None,)):
                try:
                    response = requests.post(url, json=payload, headers=headers, verify=False,
                                             timeout=REQUEST_TIMEOUT)
                    response.raise_for_status()
                    if not response.content.strip():
                        raise RuntimeError("empty answer from INS")
                    if is_error_envelope(decode_body(response.content)):
                        raise RuntimeError("INS error message instead of data")
                    break
                except (requests.Timeout, requests.ConnectionError, RuntimeError) as e:
                    if wait is None:
                        raise
                    tqdm.write(f"    {judet_name}: {e.__class__.__name__}, retrying in {wait} s")
                    time.sleep(wait)

            # Check for errors
            response_text = response.content.decode('utf-8', errors='ignore')
            if ('celule' in response_text.lower() and '30000' in response_text) or \
               ('pragul' in response_text.lower() and 'celule' in response_text.lower()):
                # Skipping a county would write a file that silently lacks it.
                tqdm.write(f"    ERROR: {judet_name} exceeds the cell limit; {matrix_code} not written")
                logger.error(f"{matrix_code} - Judet {judet_name} exceeds cell limit")
                return False

            # Save partial file
            partial_file = os.path.join(partial_dir, f"{matrix_code}_{judet_name}.csv")
            with open(partial_file, 'wb') as f:
                f.write(response.content)
            partial_files.append(partial_file)

            # Read and accumulate data
            with open(partial_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                if lines:
                    if header_row is None:
                        header_row = lines[0]
                    # Add data rows (skip header)
                    data_rows = [line for line in lines[1:] if line.strip()]
                    all_data_rows.extend(data_rows)
                    tqdm.write(f"    Got {len(data_rows)} rows from {judet_name}")

        except Exception as e:
            tqdm.write(f"    ERROR fetching {judet_name}: {e}; {matrix_code} not written")
            logger.error(f"{matrix_code} - Error fetching Judet {judet_name}: {e}")
            return False

    # Combine all partial files
    if not all_data_rows:
        tqdm.write(f"ERROR: No data collected for {matrix_code}")
        return False

    combined_file = os.path.join(output_dir, f"{matrix_code}.csv")
    with open(combined_file, 'w', encoding='utf-8') as f:
        if header_row:
            f.write(header_row)
        for row in all_data_rows:
            f.write(row)

    tqdm.write(f"SUCCESS: Combined {len(all_data_rows)} rows from {len(partial_files)} Judete")
    tqdm.write(f"Saved to {combined_file}")
    # The per-county files duplicate the combined CSV; keep only the result.
    for f in partial_files:
        try:
            os.remove(f)
        except OSError:
            pass

    # Log success
    judet_logger.info(f"{matrix_code} - Successfully fetched using Judet-split approach ({len(partial_files)} Judete, {len(all_data_rows)} rows)")

    return True


# INS answers a header-only CSV (no error) when one dimension carries too many
# options in a single /pivot request: EXP101F/EXP102F (1,261/1,274 NC groups) came
# back "empty" this way. The R TEMPO package splits dimensions above 300 options
# into chunks of 100; we do the same.
MAX_DIM_OPTIONS = 300
DIM_CHUNK = 100
CHUNK_DELAY = 0.5  # seconds between chunk requests


def query_dims_options(matrix_def: Dict) -> list:
    """Per-dimension options as encode_query_parameters sends them (exact 'Total' dropped)."""
    out = []
    for dim in matrix_def.get('dimensionsMap', []):
        opts = [o for o in dim['options'] if o['label'].strip().lower() != 'total']
        out.append(opts if opts and len(dim['options']) > 1 else dim['options'])
    return out


def exceeds_dim_limit(matrix_def: Dict, max_dim_options: int = MAX_DIM_OPTIONS) -> bool:
    return any(len(o) > max_dim_options for o in query_dims_options(matrix_def))


def generate_chunks(dims_options: list, cell_limit: int = 25000,
                    max_dim_options: int = MAX_DIM_OPTIONS, dim_chunk: int = DIM_CHUNK):
    """
    Recursively yield option-subsets per dimension, each combination with ≤cell_limit total
    cells and no dimension above max_dim_options options.
    dims_options: list of option-lists, one per dimension (non-Total options already filtered).
    """
    for i, opts in enumerate(dims_options):
        if len(opts) > max_dim_options:
            for start in range(0, len(opts), dim_chunk):
                subset = list(dims_options)
                subset[i] = opts[start:start + dim_chunk]
                yield from generate_chunks(subset, cell_limit, max_dim_options, dim_chunk)
            return

    total = 1
    for o in dims_options:
        total *= len(o)

    if total <= cell_limit:
        yield list(dims_options)
        return

    # Split the largest dimension to bring cells under limit
    max_idx = max(range(len(dims_options)), key=lambda i: len(dims_options[i]))
    max_opts = dims_options[max_idx]
    other_cells = total // len(max_opts)
    chunk_size = max(1, cell_limit // other_cells) if other_cells > 0 else 1

    for start in range(0, len(max_opts), chunk_size):
        subset = list(dims_options)
        subset[max_idx] = max_opts[start:start + chunk_size]
        yield from generate_chunks(subset, cell_limit, max_dim_options, dim_chunk)


def fetch_by_generic_chunks(matrix_code: str, matrix_def: Dict, output_dir: str,
                             cell_limit: int = 25000, max_chunks: int = 5000) -> bool:
    """
    Fetch oversized dataset by splitting large dimensions into chunks ≤cell_limit cells each.
    Returns False if dataset would need more than max_chunks requests (too large to recover).
    """
    dims_options = query_dims_options(matrix_def)

    # Pre-collect all chunks to check feasibility before making any requests
    chunk_list = []
    for chunk_opts in generate_chunks(dims_options, cell_limit):
        chunk_list.append(chunk_opts)
        if len(chunk_list) > max_chunks:
            tqdm.write(f"GENERIC-CHUNK SKIP: {matrix_code} requires >{max_chunks} chunks, too large")
            logger.warning(f"{matrix_code} - generic chunking aborted: >{max_chunks} chunks needed")
            return False

    tqdm.write(f"GENERIC-CHUNK: {matrix_code} — {len(chunk_list)} chunks to fetch")
    logger.info(f"{matrix_code} - generic chunking: {len(chunk_list)} chunks at {cell_limit:,} cells/chunk")

    url = 'http://statistici.insse.ro:8077/tempo-ins/pivot'
    headers = {
        'Accept': 'application/json, text/plain, */*',
        'Accept-Language': 'en-GB,en;q=0.7',
        'Cache-Control': 'no-cache',
        'Connection': 'keep-alive',
        'Content-Type': 'application/json',
        'Origin': 'http://statistici.insse.ro:8077',
        'Pragma': 'no-cache',
        'Referer': 'http://statistici.insse.ro:8077/tempo-online/',
        'Sec-GPC': '1',
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36'
    }

    # All-or-nothing: a chunk that errors or hits the cell limit fails the whole
    # matrix. Publishing the other chunks would be a silently partial dataset.
    header_row = None
    all_data_rows = []

    for i, chunk_opts in enumerate(tqdm(chunk_list, desc=f"Chunks {matrix_code}", leave=False)):
        if i and CHUNK_DELAY:
            time.sleep(CHUNK_DELAY)
        modified = copy.deepcopy(matrix_def)
        for j, dim in enumerate(modified['dimensionsMap']):
            dim['options'] = chunk_opts[j]

        payload = convert_to_pivot_payload(modified, matrix_code, include_totals=False)

        try:
            response = post_pivot(f"{matrix_code} chunk {i}", url, payload, headers, 60)
            text = response.content.decode('utf-8', errors='ignore')
        except Exception as e:
            logger.error(f"{matrix_code} chunk {i} - request error: {e}")
            tqdm.write(f"GENERIC-CHUNK FAILED: {matrix_code} chunk {i}: {e}")
            return False

        if ('celule' in text.lower() and '30000' in text) or \
           ('pragul' in text.lower() and 'celule' in text.lower()):
            logger.warning(f"{matrix_code} chunk {i} - API cell limit hit")
            tqdm.write(f"GENERIC-CHUNK FAILED: {matrix_code} chunk {i} hit the API cell limit")
            return False

        lines = [l for l in text.splitlines(keepends=True) if l.strip()]
        if header_row is None:
            header_row = lines[0]
        elif lines[0] != header_row:
            logger.error(f"{matrix_code} chunk {i} - header differs: {lines[0]!r} vs {header_row!r}")
            tqdm.write(f"GENERIC-CHUNK FAILED: {matrix_code} chunk {i} returned a different header")
            return False
        all_data_rows.extend(lines[1:])

    if not all_data_rows:
        tqdm.write(f"GENERIC-CHUNK FAILED: {matrix_code} - no data collected")
        return False

    output_file = os.path.join(output_dir, f"{matrix_code}.csv")
    tmp_file = output_file + ".part"
    with open(tmp_file, 'w', encoding='utf-8') as f:
        f.write(header_row)
        for row in all_data_rows:
            f.write(row)
    os.replace(tmp_file, output_file)

    tqdm.write(f"GENERIC-CHUNK SUCCESS: {matrix_code} - {len(all_data_rows)} rows from {len(chunk_list)} chunks")
    generic_chunk_logger.info(f"{matrix_code} - {len(chunk_list)} chunks, {len(all_data_rows)} rows")
    return True


EXIT_FETCH_FAILED = 1
EXIT_EMPTY_DATASET = 3  # INS returned only a header row even after retries (not retryable)


class FetchIncomplete(Exception):
    """A matrix could not be fetched; the process must exit nonzero."""
    exit_code = EXIT_FETCH_FAILED


class EmptyDataset(FetchIncomplete):
    """The API answered but the dataset has no data rows (even with Totals)."""
    exit_code = EXIT_EMPTY_DATASET


def fetch_insse_pivot_data(matrix_code: str, matrix_def: Dict, output_dir: str, force_overwrite: bool = False) -> None:
    """
    Fetch data from INSSE Pivot API using the matrix definition.

    Args:
        matrix_code: The code of the matrix (e.g., 'POP108B')
        matrix_def: The loaded matrix definition dictionary
        output_dir: Directory to save output files
        force_overwrite: If True, overwrite existing files. If False, skip existing files.
    """
    # Check if file already exists
    output_file = os.path.join(output_dir, f"{matrix_code}.csv")
    if os.path.exists(output_file) and not force_overwrite:
        tqdm.write(f"File {output_file} already exists, skipping {matrix_code}")
        return

    # Calculate expected cell count BEFORE making request
    cell_count = calculate_cell_count(matrix_def, include_totals=False)
    cell_limit = 275000  # Safe margin below actual API limit

    if cell_count > cell_limit:
        tqdm.write(f"WARNING: Estimated {cell_count:,} cells exceeds limit ({cell_limit:,})")

        # Check if we can use Judet-split approach
        has_both, judete_dim, localitati_dim = has_judete_and_localitati(matrix_def)

        if has_both:
            # Use Judet-split approach directly for oversized datasets with both dimensions
            tqdm.write(f"Dataset has Judete+Localitati dimensions, using Judet-split approach...")
            logger.info(f"{matrix_code} - Using Judet-split approach for oversized dataset ({cell_count:,} cells)")

            try:
                # Load SIRUTA mapping
                siruta_map = load_siruta_mapping()

                # Attempt Judet-split fetch
                success = fetch_by_judet_split(
                    matrix_code, matrix_def, output_dir,
                    judete_dim, localitati_dim, siruta_map
                )

                if success:
                    # Verify the combined file has data
                    retry_row_count = count_csv_rows(output_file)
                    if retry_row_count > 0:
                        success_msg = f"JUDET-SPLIT SUCCESS: {matrix_code} fetched {retry_row_count} rows"
                        tqdm.write(success_msg)
                        logger.info(f"{matrix_code}.csv - {success_msg}")
                        return  # Success, exit function

                tqdm.write(f"JUDET-SPLIT FAILED: Could not fetch data")
                logger.warning(f"{matrix_code}.csv - Judet-split fetch failed for oversized dataset")

            except Exception as e:
                tqdm.write(f"JUDET-SPLIT EXCEPTION: {e}")
                logger.error(f"{matrix_code}.csv - Judet-split failed: {e}")

        # Try generic dimension chunking as fallback
        tqdm.write(f"Attempting generic dimension chunking for {matrix_code} ({cell_count:,} cells)...")
        logger.info(f"{matrix_code} - attempting generic dimension chunking ({cell_count:,} cells)")
        try:
            success = fetch_by_generic_chunks(matrix_code, matrix_def, output_dir)
            if success:
                retry_row_count = count_csv_rows(output_file)
                if retry_row_count > 0:
                    tqdm.write(f"GENERIC-CHUNK SUCCESS: {matrix_code} fetched {retry_row_count} rows")
                    logger.info(f"{matrix_code}.csv - generic chunk succeeded with {retry_row_count} rows")
                    return
        except Exception as e:
            tqdm.write(f"GENERIC-CHUNK EXCEPTION: {e}")
            logger.error(f"{matrix_code}.csv - generic chunk failed: {e}")

        # Cannot handle this oversized dataset - skip it
        warning_msg = f"SKIPPED: {matrix_code} - {cell_count:,} cells exceeds limit. Needs sequential dimension processing."
        tqdm.write(warning_msg)
        oversized_logger.warning(f"{matrix_code} - {cell_count:,} cells (limit: {cell_limit:,})")
        logger.warning(warning_msg)
        raise FetchIncomplete(warning_msg)

    tqdm.write(f"Estimated cells: {cell_count:,}")

    # Convert to pivot payload format
    tqdm.write(f"Converting matrix definition for {matrix_code} to pivot payload format")
    payload = convert_to_pivot_payload(matrix_def, matrix_code)
    
    # Save payload for reference (commented out as per previous script)
    # payload_file = os.path.join(output_dir, f"pivot-payload-{matrix_code}.json")
    # with open(payload_file, 'w', encoding='utf-8') as f:
    #     json.dump(payload, f, ensure_ascii=False, indent=2)
    
    # Prepare request
    url = 'http://statistici.insse.ro:8077/tempo-ins/pivot'
    headers = {
        'Accept': 'application/json, text/plain, */*',
        'Accept-Language': 'en-GB,en;q=0.7',
        'Cache-Control': 'no-cache',
        'Connection': 'keep-alive',
        'Content-Type': 'application/json',
        'Origin': 'http://statistici.insse.ro:8077',
        'Pragma': 'no-cache',
        'Referer': 'http://statistici.insse.ro:8077/tempo-online/',
        'Sec-GPC': '1',
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36'
    }
    
    try:
        # Make request
        tqdm.write(f"Making pivot request for {matrix_code}")
        response = post_pivot(matrix_code, url, payload, headers, REQUEST_TIMEOUT)

        # Check for cell limit error from INS API
        # Error message: "Selectia dvs actuala ar solicita X celule... pragul de 30000 de celule"
        response_text = response.content.decode('utf-8', errors='ignore')
        if ('celule' in response_text.lower() and '30000' in response_text) or \
           ('pragul' in response_text.lower() and 'celule' in response_text.lower()):
            error_msg = f"SKIPPED: {matrix_code} - Query exceeds INS API cell limit (30,000 cells)"
            tqdm.write(error_msg)
            logger.warning(f"{matrix_code}.csv - {error_msg} | Response: {response_text[:500]}")
            # Don't save the error response as a CSV file
            raise FetchIncomplete(error_msg)

        # Save CSV response
        with open(output_file, 'wb') as f:
            f.write(response.content)
        tqdm.write(f"Saved pivot data to {output_file}")

        # Check if CSV has data rows
        row_count = count_csv_rows(output_file)
        if row_count == 0:
            warning_msg = f"WARNING: {matrix_code}.csv has only header row (no data rows)"
            tqdm.write(warning_msg)

            # Log detailed information about empty dataset
            response_headers = dict(response.headers)
            content_length = response_headers.get('Content-Length', 'N/A')
            content_type = response_headers.get('Content-Type', 'N/A')

            # Get first 1000 chars of response for debugging
            response_preview = response_text[:1000] if len(response_text) <= 1000 else response_text[:1000] + '...'

            logger.warning(
                f"{matrix_code}.csv - Empty dataset (excluding Totals) | "
                f"Content-Length: {content_length} | "
                f"Content-Type: {content_type} | "
                f"Status: {response.status_code} | "
                f"Response headers: {response_headers} | "
                f"Response content: {response_preview}"
            )

            # Check if this dataset has both Judete and Localitati dimensions
            has_both, judete_dim, localitati_dim = has_judete_and_localitati(matrix_def)

            if not has_both and exceeds_dim_limit(matrix_def):
                # Header-only is how INS answers a dimension with too many options.
                tqdm.write(f"{matrix_code}: a dimension has >{MAX_DIM_OPTIONS} options, retrying in chunks")
                logger.info(f"{matrix_code} - header-only response, retrying with per-dimension chunks")
                if fetch_by_generic_chunks(matrix_code, matrix_def, output_dir) and count_csv_rows(output_file) > 0:
                    return
                # Don't leave the header-only file behind: later runs would skip it as fetched.
                os.remove(output_file)
                raise FetchIncomplete(f"{matrix_code}: chunked retry failed (dimension above {MAX_DIM_OPTIONS} options)")

            if has_both:
                # RETRY using Judet-split approach
                tqdm.write(f"Dataset has both Judete and Localitati dimensions")
                tqdm.write(f"Retrying {matrix_code} using Judet-split approach...")
                logger.info(f"{matrix_code} - Retrying with Judet-split approach")

                try:
                    # Load SIRUTA mapping
                    siruta_map = load_siruta_mapping()

                    # Attempt Judet-split fetch
                    success = fetch_by_judet_split(
                        matrix_code, matrix_def, output_dir,
                        judete_dim, localitati_dim, siruta_map
                    )

                    if success:
                        # Verify the combined file has data
                        retry_row_count = count_csv_rows(output_file)
                        if retry_row_count > 0:
                            success_msg = f"JUDET-SPLIT SUCCESS: {matrix_code} now has {retry_row_count} rows"
                            tqdm.write(success_msg)
                            logger.info(f"{matrix_code}.csv - {success_msg}")
                            return  # Success, exit function
                        else:
                            tqdm.write(f"JUDET-SPLIT FAILED: {matrix_code} still has no data")
                            logger.warning(f"{matrix_code}.csv - Judet-split produced no data")
                    else:
                        tqdm.write(f"JUDET-SPLIT FAILED: Could not fetch data")
                        logger.warning(f"{matrix_code}.csv - Judet-split fetch failed")

                except Exception as e:
                    tqdm.write(f"JUDET-SPLIT EXCEPTION: {e}")
                    logger.error(f"{matrix_code}.csv - Judet-split retry failed: {e}")

            # FALLBACK: RETRY with "Total" options included
            tqdm.write(f"Retrying {matrix_code} WITH 'Total' options included...")
            logger.info(f"{matrix_code} - Retrying with include_totals=True")

            try:
                # Create new payload with totals included
                payload_with_totals = convert_to_pivot_payload(matrix_def, matrix_code, include_totals=True)

                # Make retry request, after a pause: an immediate one repeats a transient answer
                time.sleep(TOTALS_RETRY_WAIT)
                retry_response = post_pivot(matrix_code, url, payload_with_totals, headers, REQUEST_TIMEOUT)

                # Check for cell limit error on retry
                retry_text = retry_response.content.decode('utf-8', errors='ignore')
                if ('celule' in retry_text.lower() and '30000' in retry_text) or \
                   ('pragul' in retry_text.lower() and 'celule' in retry_text.lower()):
                    error_msg = f"RETRY FAILED: {matrix_code} - Query with Totals exceeds INS API cell limit (30,000 cells)"
                    tqdm.write(error_msg)
                    logger.warning(f"{matrix_code}.csv - {error_msg}")
                    # Keep the original empty file
                else:
                    # Save retry response
                    with open(output_file, 'wb') as f:
                        f.write(retry_response.content)

                    # Check if retry produced data
                    retry_row_count = count_csv_rows(output_file)
                    if retry_row_count > 0:
                        success_msg = f"RETRY SUCCESS: {matrix_code} now has {retry_row_count} rows with 'Total' options included"
                        tqdm.write(success_msg)
                        logger.info(f"{matrix_code}.csv - {success_msg}")
                        return
                    else:
                        fail_msg = f"RETRY FAILED: {matrix_code} still has no data even with 'Total' options"
                        tqdm.write(fail_msg)
                        logger.warning(f"{matrix_code}.csv - {fail_msg}")

                        # Also fetch Excel/HTML version to help diagnose the issue
                        try:
                            tqdm.write(f"Fetching Excel/HTML version for diagnosis...")
                            debug_folder = os.path.join("data/logs/empty-datasets")
                            os.makedirs(debug_folder, exist_ok=True)
                            fetch_insse_excel_data(matrix_code, matrix_def, debug_folder, force_overwrite=True)
                            tqdm.write(f"Saved diagnostic Excel/HTML to {debug_folder}/{matrix_code}.xls")
                        except Exception as e:
                            tqdm.write(f"Failed to fetch diagnostic Excel/HTML: {e}")

            except FetchIncomplete:
                pathlib.Path(output_file).unlink(missing_ok=True)   # not fetched: no header-only file
                raise
            except Exception as e:
                tqdm.write(f"RETRY EXCEPTION: Failed to retry {matrix_code} with Totals: {e}")
                logger.error(f"{matrix_code}.csv - Retry with Totals failed: {e}")
                # A failed request proves nothing about the dataset: retryable, not "empty".
                raise FetchIncomplete(f"{matrix_code}: Totals retry failed: {e}") from e

            raise EmptyDataset(f"{matrix_code}: no data rows after all retries")

        elif row_count > 0:
            tqdm.write(f"Dataset has {row_count} data rows")
        
    except FetchIncomplete:
        raise
    except requests.exceptions.RequestException as e:
        tqdm.write(f"Error making pivot request for {matrix_code}: {e}")
        if hasattr(e.response, 'text'):
            tqdm.write(f"Response content: {e.response.text[:500]}")
        raise
    except Exception as e:
        tqdm.write(f"Unexpected error processing {matrix_code} pivot: {e}")
        raise

def fetch_insse_excel_data(matrix_code: str, matrix_def: Dict, output_dir: str, force_overwrite: bool = False) -> None:
    """
    Fetch Excel data from INSSE Excel API using the matrix definition.
    Note: The Excel endpoint actually returns HTML table format, not true Excel files.
    
    Args:
        matrix_code: The code of the matrix (e.g., 'POP108B')
        matrix_def: The loaded matrix definition dictionary
        output_dir: Directory to save output files
        force_overwrite: If True, overwrite existing files. If False, skip existing files.
    """
    # Check if file already exists
    output_file = os.path.join(output_dir, f"{matrix_code}.xls")
    if os.path.exists(output_file) and not force_overwrite:
        tqdm.write(f"File {output_file} already exists, skipping {matrix_code}")
        return
    
    # Convert to excel payload format (same as pivot)
    tqdm.write(f"Converting matrix definition for {matrix_code} to excel payload format")
    payload = convert_to_pivot_payload(matrix_def, matrix_code)
    
    # Prepare request
    url = 'http://statistici.insse.ro:8077/tempo-ins/excel'
    headers = {
        'Accept': 'application/json, text/plain, */*',
        'Accept-Language': 'en-GB,en;q=0.7',
        'Cache-Control': 'no-cache',
        'Connection': 'keep-alive',
        'Content-Type': 'application/json',
        'Origin': 'http://statistici.insse.ro:8077',
        'Pragma': 'no-cache',
        'Referer': 'http://statistici.insse.ro:8077/tempo-online/',
        'Sec-GPC': '1',
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36'
    }
    
    try:
        # Make request
        tqdm.write(f"Making excel request for {matrix_code}")
        response = requests.post(url, json=payload, headers=headers, verify=False, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        
        # Save Excel response
        with open(output_file, 'wb') as f:
            f.write(response.content)
        tqdm.write(f"Saved excel data to {output_file}")
        
    except requests.exceptions.RequestException as e:
        tqdm.write(f"Error making excel request for {matrix_code}: {e}")
        if hasattr(e.response, 'text'):
            tqdm.write(f"Response content: {e.response.text[:500]}")
        raise
    except Exception as e:
        tqdm.write(f"Unexpected error processing {matrix_code} excel: {e}")
        raise

def process_matrices_folder(input_folder: str, output_folder: str, xls_output_folder: str, force_overwrite: bool = False, download_xls: bool = False) -> int:
    """
    Process all JSON files in the input folder and fetch their pivot data (CSV and optionally Excel).
    
    Args:
        input_folder: Path to folder containing matrix definition JSON files
        output_folder: Path to folder where CSV results should be saved
        xls_output_folder: Path to folder where Excel results should be saved
        force_overwrite: If True, overwrite existing files. If False, skip existing files.
        download_xls: If True, also download Excel/HTML files. If False, only download CSV files.
    """
    # Create output folders if they don't exist
    os.makedirs(output_folder, exist_ok=True)
    if download_xls:
        os.makedirs(xls_output_folder, exist_ok=True)
    
    # Get all JSON files in input folder
    input_path = pathlib.Path(input_folder)
    json_files = list(input_path.glob('*.json'))
    
    if not json_files:
        logger.error(f"No JSON files found in {input_folder}")
        return 1
    
    logger.info(f"Found {len(json_files)} JSON files to process")
    
    failures = []
    # Add progress bar for batch processing
    with tqdm(json_files, desc="Processing matrices", unit="matrix") as pbar:
        for json_file in pbar:
            try:
                # Extract matrix code from filename (assuming format like "POP107D sample.json")
                matrix_code = json_file.stem.split()[0]
                
                # Update progress bar description
                pbar.set_description(f"Processing {matrix_code}")
                tqdm.write(f"Processing {json_file.name}")
                
                # Load matrix definition
                matrix_def = load_matrix_definition(str(json_file))
                
                # Fetch CSV data
                fetch_insse_pivot_data(matrix_code, matrix_def, output_folder, force_overwrite)
                
                # Fetch Excel data only if requested
                if download_xls:
                    fetch_insse_excel_data(matrix_code, matrix_def, xls_output_folder, force_overwrite)
                
            except Exception as e:
                tqdm.write(f"Error processing {json_file.name}: {e}")
                failures.append(json_file.stem)
                continue

    logger.info("Finished processing all matrix files")
    if failures:
        logger.error(f"{len(failures)} matrices failed: {', '.join(failures[:20])}")
        return EXIT_FETCH_FAILED
    return 0

def process_single_matrix(matrix_code: str, input_folder: str, output_folder: str, xls_output_folder: str, force_overwrite: bool = False, download_xls: bool = False) -> None:
    """
    Process a single matrix by its code (CSV and optionally Excel).
    
    Args:
        matrix_code: The matrix code to process (e.g., 'POP107D')
        input_folder: Path to folder containing matrix definition JSON files
        output_folder: Path to folder where CSV results should be saved
        xls_output_folder: Path to folder where Excel results should be saved
        force_overwrite: If True, overwrite existing files. If False, skip existing files.
        download_xls: If True, also download Excel/HTML files. If False, only download CSV files.
    """
    # Create output folders if they don't exist
    os.makedirs(output_folder, exist_ok=True)
    if download_xls:
        os.makedirs(xls_output_folder, exist_ok=True)
    
    # Find the JSON file for this matrix code
    input_path = pathlib.Path(input_folder)
    json_files = list(input_path.glob(f'{matrix_code}*.json'))
    
    if not json_files:
        raise FileNotFoundError(f"No JSON file found for matrix code '{matrix_code}' in {input_folder}")
    
    if len(json_files) > 1:
        logger.warning(f"Multiple files found for matrix code '{matrix_code}', using first one: {json_files[0].name}")
    
    json_file = json_files[0]
    
    try:
        # Determine total steps based on whether XLS download is enabled
        total_steps = 2 if download_xls else 1
        
        # Add progress bar for single matrix processing
        with tqdm(total=total_steps, desc=f"Processing {matrix_code}", unit="file") as pbar:
            tqdm.write(f"Processing single matrix: {json_file.name}")
            
            # Load matrix definition
            matrix_def = load_matrix_definition(str(json_file))
            
            # Fetch CSV data
            pbar.set_description(f"Downloading CSV for {matrix_code}")
            fetch_insse_pivot_data(matrix_code, matrix_def, output_folder, force_overwrite)
            pbar.update(1)
            # time.sleep(1)
            # Fetch Excel data only if requested
            if download_xls:
                # wait 1 second
                # time.sleep(1)
                pbar.set_description(f"Downloading Excel for {matrix_code}")
                fetch_insse_excel_data(matrix_code, matrix_def, xls_output_folder, force_overwrite)
                pbar.update(1)
            
            tqdm.write(f"Successfully processed matrix {matrix_code}")
        
    except Exception as e:
        tqdm.write(f"Error processing matrix {matrix_code}: {e}")
        raise

def main(argv=None) -> int:
    """CLI entry. Exit codes: 0 ok, 1 fetch failure, 3 empty dataset (see EmptyDataset)."""
    parser = argparse.ArgumentParser(description='Fetch CSV data from INSSE for matrices (Excel/HTML optional with --xls flag)')
    parser.add_argument('--matrix', '-m', type=str, help='Process a single matrix by code (e.g., POP107D)')
    parser.add_argument('--force', '-f', action='store_true', help='Force overwrite existing files')
    parser.add_argument('--xls', '-x', action='store_true', help='Also download Excel/HTML files (disabled by default)')
    parser.add_argument('--lang', '-l', default='ro', choices=['ro', 'en'], help='Language (default: ro)')

    args = parser.parse_args(argv)
    lang = args.lang
    input_folder = "data/2-metas/" + lang
    output_folder = "data/4-datasets/" + lang
    xls_output_folder = "data/4-datasets/xls"

    if args.matrix:
        logger.info(f"Processing single matrix: {args.matrix}")
        try:
            process_single_matrix(args.matrix, input_folder, output_folder, xls_output_folder, args.force, args.xls)
        except FetchIncomplete as e:
            logger.error(f"{args.matrix}: {e}")
            return e.exit_code
        except Exception as e:
            logger.error(f"{args.matrix}: {e}")
            return EXIT_FETCH_FAILED
        return 0
    logger.info("Processing all matrices in folder")
    return process_matrices_folder(input_folder, output_folder, xls_output_folder, args.force, args.xls)


if __name__ == "__main__":
    sys.exit(main())
