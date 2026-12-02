# Hungarian terminology for review (INS+)

First-pass Hungarian terms used in the interface, tool messages and the label translator prompt, aligned with `scripts/glossary-hu.json` (`terms`). **Confidence** is the translator's own estimate: *high* = standard KSH/everyday usage, *medium* = acceptable but a native statistician may prefer another term, *low* = coined or uncertain. Please mark changes in the right column; updating `scripts/glossary-hu.json` and the table together keeps the translator and the UI consistent.

Rules: county and place names stay the official Romanian names (the glossary lists Hungarian exonyms for reference only); numbers use a no-break-space thousands separator and a decimal comma (1 234 567,8); codes, enum values and dataset codes never change.

| Romanian | Hungarian | Confidence | Note | Reviewer |
|---|---|---|---|---|
| județ | megye | high | KSH: megye. County names stay Romanian official names in labels. | |
| regiune de dezvoltare | fejlesztési régió | high | NUTS 2 regions of Romania | |
| macroregiune | makrorégió | high | NUTS 1 | |
| regiune | régió | high |  | |
| municipiu | municípium | medium | Hungarian usage in Romania: municípium; KSH has no equivalent | |
| oraș | város | high |  | |
| comună | község | high | Romanian commune | |
| localitate | település | high |  | |
| sat | falu | high |  | |
| mediul urban | városi környezet | medium | alt.: városi térség | |
| mediul rural | vidéki környezet | medium | alt.: vidéki térség | |
| mediu de rezidență | lakókörnyezet | medium | alt.: lakóhely típusa (used in tool messages) | |
| total | összesen | high | label suffix; 'végösszeg' for the computed total in prose | |
| din care | ebből | high | sub-item marker in INS hierarchies | |
| populație | népesség | high |  | |
| populația rezidentă | lakónépesség | high | usual-residence population (KSH: lakónépesség) | |
| populația după domiciliu | lakóhely szerinti népesség | medium | legal-domicile count; KSH 'állandó népesség' is close but not identical | |
| populația stabilă | állandó népesség | medium | INS 'stabilă' = KSH állandó népesség | |
| domiciliu | állandó lakóhely | medium | legal domicile (buletin) | |
| reședința obișnuită | szokásos tartózkodási hely | high | EU statistical definition | |
| recensământ | népszámlálás | high |  | |
| născuți vii | élveszületések | high |  | |
| decese / decedați | halálozások / elhunytak | high |  | |
| sold natural | természetes szaporodás/fogyás | medium | KSH: természetes szaporodás (fogyás) | |
| sold migratoriu | vándorlási egyenleg | high |  | |
| rata natalității | születési ráta | medium | KSH: nyers születési arányszám | |
| rata mortalității | halálozási ráta | medium | KSH: nyers halálozási arányszám | |
| rata mortalității infantile | csecsemőhalandósági ráta | medium | KSH: csecsemőhalandósági arányszám | |
| speranța de viață | várható élettartam | high |  | |
| căsătorii | házasságkötések | high |  | |
| divorțuri | válások | high |  | |
| grupe de vârstă | korcsoport | high |  | |
| sexe | nem | high | column 'Sex' | |
| masculin | férfi | high |  | |
| feminin | nő | high |  | |
| rata șomajului | munkanélküliségi ráta | high |  | |
| rata șomajului înregistrat | regisztrált munkanélküliségi ráta | high |  | |
| rata șomajului BIM | ILO szerinti munkanélküliségi ráta | high | BIM = ILO (Biroul Internațional al Muncii); KSH uses 'ILO-munkanélküliség' | |
| șomeri înregistrați | regisztrált munkanélküliek | high |  | |
| populația activă | aktív népesség | high | KSH: gazdaságilag aktív népesség | |
| populația ocupată | foglalkoztatott népesség | high |  | |
| salariați | alkalmazottak | high |  | |
| număr mediu de salariați | átlagos állományi létszám | medium | KSH: átlagos állományi létszám; we use 'átlagos alkalmazotti létszám' in UI | |
| câștig salarial mediu net | nettó átlagkereset | high |  | |
| câștig salarial mediu brut | bruttó átlagkereset | high |  | |
| produs intern brut (PIB) | bruttó hazai termék (GDP) | high | KSH abbreviation GDP | |
| PIB pe locuitor | egy főre jutó GDP | high |  | |
| preț | ár | high |  | |
| indicele prețurilor de consum | fogyasztói árindex | high | KSH: fogyasztói árindex | |
| inflație | infláció | high |  | |
| rata inflației | inflációs ráta | medium |  | |
| export | export / kivitel | high | KSH: kivitel; export acceptable in labels | |
| import | import / behozatal | high | KSH: behozatal | |
| valoare FOB | FOB-érték | high |  | |
| turiști | turisták | high |  | |
| sosiri | érkezések | high | tourist arrivals | |
| înnoptări | vendégéjszakák | high | KSH: vendégéjszaka | |
| structuri de primire turistică | szálláshelyek | medium | KSH: szálláshely | |
| locuri-pat | ágyak / férőhelyek | medium |  | |
| locuințe | lakások | high |  | |
| locuințe terminate | átadott lakások | medium | KSH: épített lakás / használatba vett lakás | |
| elevi | tanulók | high |  | |
| studenți | hallgatók | high |  | |
| învățământ preuniversitar | egyetem előtti oktatás | medium | KSH: nem felsőfokú oktatás | |
| învățământ liceal | líceumi oktatás | medium | Hungarian schools in Romania say 'líceum'; KSH: gimnázium/szakközépiskola | |
| învățământ gimnazial | általános iskola felső tagozat | medium | romanian gimnaziu = grades 5-8 | |
| creșă / grădiniță | bölcsőde / óvoda | high |  | |
| paturi de spital | kórházi ágyak | high |  | |
| medici | orvosok | high |  | |
| producție | termelés | high |  | |
| cifră de afaceri | forgalom (árbevétel) | medium | KSH: nettó árbevétel | |
| agricultură | mezőgazdaság | high |  | |
| industrie | ipar | high |  | |
| energie electrică | villamos energia | high |  | |
| suprafață | terület | high | area (km²) | |
| indice | index | high |  | |
| rată | ráta / arányszám | medium | KSH prefers 'arányszám' for rates; UI uses 'ráta' | |
| medie ponderată | súlyozott átlag | high |  | |
| medie neponderată | súlyozatlan átlag | high |  | |
| aproximare | közelítés | high |  | |
| serie de timp | idősor | high |  | |
| ruptură de serie | sorozattörés | medium | alt.: idősor-törés | |
| perioadă | időszak | high |  | |
| an | év | high |  | |
| trimestru | negyedév | high |  | |
| lună | hónap | high |  | |
| anual / lunar / trimestrial | éves / havi / negyedéves | high |  | |
| variație | változás | high | KSH: változás; percentage change = százalékos változás | |
| față de anul anterior | az előző évhez képest | high |  | |
| puncte procentuale | százalékpont | high |  | |
| clasament | rangsor | high |  | |
| serie | sorozat | high |  | |
| set de date | adatkészlet | high | alt.: adathalmaz | |
| matrice (INS) | mátrix | medium | INS TEMPO term; no Hungarian equivalent | |
| dimensiune | dimenzió | high |  | |
| nomenclator CAEN | CAEN-nomenklatúra | medium | KSH: TEÁOR | |
| secțiune CAEN | CAEN-szakasz | medium | KSH: TEÁOR szakasz | |
| Institutul Național de Statistică | Országos Statisztikai Intézet (INS) | medium | Hungarian press: Országos Statisztikai Intézet | |
| sursa | forrás | high |  | |
| actualizat | frissítve | high |  | |
| metodologie | módszertan | high |  | |
| definiție | definíció | high |  | |
| observații | megjegyzések / megfigyelések | medium | 'observații' = notes in dataset context, 'megfigyelések' = data observations | |
| rețetă (indicator revizuit) | recept | low | INS+ coined term; 'átvizsgált recept' used in tool messages | |
| granularitate | részletességi szint | medium | alt.: felbontás | |
| generația datelor | adatgeneráció | low | INS+ technical term | |
| intrări - ieșiri (tabel) | ágazati kapcsolati mérleg | medium | input-output table; 'intrări' is never 'befektetés' (investment); KSH: ágazati kapcsolati mérleg |
| Anul 2008 | 2008. év | high | rule, no model: also Trimestrul II 2020 -> 2020. II. negyedév, Semestrul I 2019 -> 2019. I. félév, Luna ianuarie 2020 -> 2020. január |
| Regiunea Nord-Est | Nord-Est régió | medium | the 8 development regions keep their Romanian names (Nord-Est, Sud-Est, Sud-Muntenia, Sud-Vest Oltenia, Vest, Nord-Vest, Centru, București-Ilfov); only 'Regiunea' becomes 'régió' |
| Macroregiunea unu | 1. makrorégió | medium | rule: unu/doi/trei/patru -> 1.–4. |
