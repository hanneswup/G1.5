# Phase 0 – Dateninventar

Alle Anwenderdateien rekursiv erfasst; Arbeitsverzeichnisse, Bibliotheken und Pipeline-Code sind ausgenommen. Office-Sperrdateien werden aufgeführt, aber nicht geöffnet. Größen und SHA-256 stehen im source_manifest.csv.

## Rollen und Namenszuordnung

| role | file |
| --- | --- |
| specification | 01_Prompt/PROMPT CONFIGURATOR Rev. 01 EN.docx |
| machine_mapping | G1.5 machine model.xlsx |
| history | 00_INPUT Documents/Historical Components OdP of G1.5.xlsx |
| master | 00_INPUT Documents/Master multi-level BOM extraction Liv8 G1.5.xlsx |
| groups | 00_INPUT Documents/Cusano BOM grp_variant.xlsx |
| g2_reference | 00_INPUT Documents/Variant Configurator G2.xlsm |
| example_bom | 00_INPUT Documents/BOM Master AND BOM multi-level OdP EXAMPLE.xlsx |

## Schlüsselspalten

- Historie: Ordine di Produzione → odp; Articolo Ordine di Produzione → machine_code; Articolo BOM → code; Quantità → qty.
- Master Output: Livello → level; Padre → declared_parent_code; Figlio → code; Sequenza → source_position; CU → qty; Unità di Misura → uom; Tp → Typ der aktuellen Materialzeile (provisorisch). parent_type wird vom strukturellen Elternvorkommen abgeleitet. Keine Group-/Variant-Spalten im Master.
- Cusano Query1: COD_PADRE / COD_COMPONENTE / SEQUENZA → Beziehung; GR / VARIANTE → Gruppen-/Variantenkennzeichen; CI wird nicht ohne Bestätigung als Menge interpretiert. OPERAZIONE bleibt separat.
- OCL: letzte achtstellige Zahl im Dateinamen → odp; Formularwert Unit model → gewähltes Modell. Historie liefert den exakten AS400-Maschinencode.
- Decodifica: Seitentabelle Index / Description / Code / Meaning. Legenda enthält mehrere unvollständige Teilüberschriften.

## Arbeitsblätter

### 00_INPUT Documents/BOM Master AND BOM multi-level OdP EXAMPLE.xlsx · BOM G1.5 Machine (OdP 26000742)

656 Zeilen × 8 deklarierte Spalten. 

Erkannte Kopfzeilen (mehrere bei Formularen/Teilbereichen): Zeile 1: 1:#, 2:Level, 3:Father Material, 4:Sequence, 5:Son Material, 6:Material handling phase, 7:Son Material Description, 8:Qty.

### 00_INPUT Documents/BOM Master AND BOM multi-level OdP EXAMPLE.xlsx · BOM G1.5 Master (VS12NVD)

776 Zeilen × 8 deklarierte Spalten. 

Erkannte Kopfzeilen (mehrere bei Formularen/Teilbereichen): Zeile 1: 1:#, 2:Level, 3:Father Material, 4:Sequence, 5:Son Material, 6:Material handling phase, 7:Son Material Description, 8:Qty.

### 00_INPUT Documents/Cusano BOM grp_variant.xlsx · Query1

27018 Zeilen × 10 deklarierte Spalten. 

Erkannte Kopfzeilen (mehrere bei Formularen/Teilbereichen): Zeile 1: 1:COD_PADRE, 2:DESCRIZIONE_P, 3:COD_COMPONENTE, 4:DESCRIZIONE, 5:SEQUENZA, 6:CI, 7:OPERAZIONE, 8:GR, 9:VARIANTE, 10:DESCRIZIONE_C

### 00_INPUT Documents/Cusano BOM grp_variant.xlsx · Foglio1

1 Zeilen × 1 deklarierte Spalten. 

Erkannte Kopfzeilen (mehrere bei Formularen/Teilbereichen): keine verlässliche Tabellenkopfzeile; leer/Referenzliste

### 00_INPUT Documents/Historical Components OdP of G1.5.xlsx · MATOP00F

883816 Zeilen × 5 deklarierte Spalten. 

Erkannte Kopfzeilen (mehrere bei Formularen/Teilbereichen): Zeile 1: 1:Ordine di Produzione, 2:Articolo Ordine di Produzione, 3:Articolo BOM, 4:Descr. articolo BOM, 5:Quantità

### 00_INPUT Documents/Historical Components OdP of G1.5.xlsx · Foglio1

102 Zeilen × 1 deklarierte Spalten. 

Erkannte Kopfzeilen (mehrere bei Formularen/Teilbereichen): Zeile 1: 1:LISTA CODICI

### 00_INPUT Documents/Master multi-level BOM extraction Liv8 G1.5.xlsx · Input

102 Zeilen × 1 deklarierte Spalten. 

Erkannte Kopfzeilen (mehrere bei Formularen/Teilbereichen): Zeile 1: 1:LISTA CODICI

### 00_INPUT Documents/Master multi-level BOM extraction Liv8 G1.5.xlsx · Output

89094 Zeilen × 30 deklarierte Spalten. 

Erkannte Kopfzeilen (mehrere bei Formularen/Teilbereichen): Zeile 1: 1:#, 2:Livello, 3:Padre, 4:Sequenza, 5:Figlio, 6:Fase asserv., 7:Descrizione, 8:CU, 9:Ta, 10:Tp, 11:Tg, 12:Famiglia, 13:Costo 6, 14:Costo per Macchina, 15:Unità di Misura, 16:M/B, 17:Cod. Fornitore, 18:Fornitore, 19:Data inizio validità, 20:Data fine validità, 21:Disegno, 22:Assemblato in Linea, 23:LINEA

### 00_INPUT Documents/Master multi-level BOM extraction Liv8 G1.5.xlsx · Foglio1

66 Zeilen × 1 deklarierte Spalten. 

Erkannte Kopfzeilen (mehrere bei Formularen/Teilbereichen): keine verlässliche Tabellenkopfzeile; leer/Referenzliste

### 00_INPUT Documents/Variant Configurator G2.xlsm · Configuratore

1468 Zeilen × 16383 deklarierte Spalten. sparse/form layout; declared columns inflated by formatting

Erkannte Kopfzeilen (mehrere bei Formularen/Teilbereichen): Zeile 1: 15:MODELLI, 19:MAT. RECIPIENTE, 22:FINITURA RECIPIENTE, 25:TENSIONE ELETTRICA, 28:VERSIONE, 31:ALIMEN.GUARNIZIONI, 34:ECO, 37:GRUPPO GENER. VUOTO, 40:RIDUTTORE DI PRESSIONE LINEA VAPORE, 43:TEST ARIA, 46:TEST VAPORE, 49:DEGASATORE, 52:SISTEMA DI CARICO DEL PRODOTTO, 55:CONVOGL. VDS, 58:MANOMETRI VANO TECNICO (C14), 61:PANNELLATURE OPTIONAL, 64:SMONTAGGIO, 67:VASCA RECUPERO CONDENSE, 70:ANCORAGGIO ANTISIMICO, 73:MANOMETRI, 76:CONTATTI AUSILIARI, 79:PANNELLI OP. HMI, 82:UPS, 85:STEELCODATA, 88:REGISTR. INDIP. (C14), 91:RFID PER OPERATORE, 94:BARCODE SCANNER, 97:AUTOSTART, 100:ISOLAMENTO ACUSTICO, 103:PRESSOSTATO AGGIUNTIVO PS70/PS70A, 106:SCARICO AUT. GV, 109:CONN.LATO CARICO, 112:LINGUA HMI, 115:IMBALLO; Zeile 80: 14:DESCRIZIONE, 15:CAMPO, 17:NOTE PROVVISORIE, 19:CODICE UDI ?; Zeile 118: 1:VS4, 2:VS6, 3:VS8, 4:VS10, 5:VS12, 6:N, 7:P, 8:V, 9:E, 10:I, 11:EV, 12:EI, 14:FILTRO, 15:Numero parte, 16:Revisione, 17:Descrizione, 18:QTÀ, 19:CODICE, 20:Link DISEGNO, 21:SPARE PART GROUP

### 00_INPUT Documents/Variant Configurator G2.xlsm · Revisioni

41 Zeilen × 4 deklarierte Spalten. 

Erkannte Kopfzeilen (mehrere bei Formularen/Teilbereichen): Zeile 2: 1:01, 2:Variato le formule di + di 400 codici per inserire versione VS SC ; Aggiunto codici nuovi BM per VS SC ; Aggiunto revisione al nome file ; aggiunto foglio Revisioni. Inserito particolari per opt antisismico anche su serie H e Verticali con vaschetta raccogligocce., 3:N/A; Zeile 5: 1:04, 2:Aggiunto portatarga SELO per mercato Cinese H1091252A; aggiunto cod. H2165790A per le VS6H con degasatore; aggiornato revisione pannelli; aggiunto codici 4DS-UPS; aggiunto cod. H9025127A e H9025128A per QE VS4G2; aggiunto cod. H0300548A anche per VS SLIM;aggiunto lingua RUMENO, 3:N/A; Zeile 8: 1:07, 2:Revisionato assieme ADS per passaggio cavi con sistema Icotek; Rimosso nota "togliere dal BM" sul codice I25117 - Aggiunto formule per opzione manometri Cina - Messo qtà Sensore NCG a zero perché gestito come accessorio - Rimesso formula aggiornamento automatico filtro - Aggiunto pannello boccaporto con asole per Hupfer - aggiunto PT con opzione NANODAC, 3:N/A; Zeile 11: 1:10, 2:EC 026-24 _ Cambiato i gruppi pompa/scambiatori da KELVION a ONDA - H0300933A, H0300934A, H0300935A, H0300936A, H0300937A, H0300939A (+ aggiunto bypass su ECO2) + corretto bug su CHOICE NOT ALLOWED sulle tensioni. + revisionato gruppi H0264400E, H0299110D, H0300206B, H0299225A, H0299226A, H0299227A, H0299228A, H3014700B + aggiunto componenti con predisposizione 4d + Cambiato LIVELLO VISIVO H5071936B in H0300855A+ aggiunto formula su H2165836A + cambiato assieme movimentazione porta da H0286200 a H0300071B + H0300548B->C, 3:709/24, 4:2024-08-27 00:00:00; Zeile 12: 1:11, 2:EC_042_24  modifiche distinte QE per cambio codici PILZ. I24112 passa a I27692. I24984 passa a I27691. A seguito della gestione cablaggio porte da parte nell'UT vengono portate a 0 i codici relativi all'HMI e memoria. Di conseguenza viene aggiornata la revisione dei BM relativi / formule su codici H5067000,H5072655
Riga 1035: eliminata formula =SE($O$77=$AB$2;"X";"") --> Non verrà più richiesto di togliere 1x I25116 quando versione solo "V" in quanto codice già non presente negli assiemi BM
Aggiornamento revisione assiemi
Aggiunto H2164631A quando ci sono i conveyor
Revisionato assieme pompe remotate ECO1 - ECO2  (25/10/1968)
Revisionato copertina VS15/2 H (13/11/2024), 3:scheda 6/25, 4:2024-01-16 00:00:00; Zeile 14: 1:13, 2:Aggiunto flessibile I25967 L=2000  e I25870 L=1400 per utenze Chilled + H0264600F
Aggiunto N°1 pz dl cod. H2165790B
Revisionato dis. H2164886C--> D
Aggiunto assiemi H0301093A - H0301094A Per vers. 8-10-12 SC (16/12/24)
Revisionato H5069800D-->E   H5071993C-->D  (17/12/24)
Aggiunto codici QE e BM per vers. pompa olio (20/12/24)
Tolto livellostato dal tank di scarico con POMPE REMOTATE
Sistemato formule per pannelli VS H G2 con manometri WIKA x CINA (Ora escono, poi ci sono al primo livello le indicazioni x togliere i manometri standard e aggiungere i Wika)
Sistemato formula per H4086900, non usciva con opzione conveyor da ambo i lati
Revisionato cod. H0299618 da "A" a "B" e H0299625 da "A" a "B".
Revisionato H0300071B -> C  (sostituito riduttore motore e pistrina micro)
Revisionato H0261400C -> D  -  H0261500B -> C     (piastrina micro)
Inserito versione SW / Disegno elettrico e Manuale - Perchè la modifica del pulsante di reset deve essere congiunta
Inserito quadro elettrico per pompe remotate H9025349A (mancava)
Modificato formule per assiemi resistenze (non uscivano con modelli SC)
Assiemi resistenze generatore da Rev.B a Rev.C (introduzione resistenze 415V)
Aggiunto formule e codici nuovi per assiemi resistenze da 220/230/380V 50/60hz - H9025355A-H9025356A-H9025357A-H9025358A-H9025359A-H9025360A-H9025361A
Aggiornato H5072057A->B tolto valvola manuale su gruppo AIR DETECTOR come da modifica in p&id
Revisionato assiemi tetto di tutte le VS Slim e Serie H (No SC) 13/03/25  (aggiunto fori per pannellatura aggiuntiva SteelcoRevisionato 
Revisionato assieme Air Tight VS slim, 3:scheda 272/25, 4:2025-03-18 00:00:00; Zeile 15: 1:14, 2:Aggiunte righe con assorbimenti elettrici per etichetta certificazione MDR
Aggiunto campo scelta macchina smontata o intera (25/03/25)
Aggiunto imballi - casse intere (25/03/25)
Revisionato gruppo Eco Vac H0301079A--> B (25/03/25)
Revisionato basamenti telaio VS SLIM 8-10-12 (27/03/25)
Aggiornamento codici gruppo pneumatico per configurazione Indirect Steam + Air Detector
Per tensione 220V/50Hz e 220V/60Hz aggiunta formula > SCELTA NON AMMESSA
Modifica formule per assiemi resistenze 220/230/380V > 64kW e 80kW disponibili solo per 380V, non disponibile per 220V e 230V
Aggiunti assieme resistenze + cavi per serie SC (non andavano bene quelli della serie V > Serie SC prevede cavi più lunghi)
Revisionati gruppi H5068200D -> E     H5071989C -> D  (03/04/2025)
Revisionato assiemi H5071972E-H5071962E- H5071961C-H5071983C-H5072082D-H5072077B-H5072081B-H5072350C-H5072351B-H5072352C (sostituito flangia H5018200C con la H5072690A) (04-04-25)
Revisionato H0300171C-->D (sostituito viti tensionamento cinghia) (11-04-2025)
Revisionati assiemi BM unità SC per allineamento cablaggio Covi con SMC
Aggiunte righe con l'indicazione dello schema pneumatico in uso
Inserita colonna "U" SPARE PART GROUP - indicazione del gruppo per gli esplosi 
Sostituito H0300322A con H0300804B FILTRO SCARICO VS G2 H NEW
Sostituito H0165700A con H0300812B FILTRO SCARICO CAMERA VS CON LINGUETTE
Cambiato codice convertitore DC/DC per accessorio bar code da I27070 (fuori produzione) a I28321
Aggiunto lingua BULGARO (29/08/25); Zeile 16: 1:15, 2:Aggiornamento BM versioni EV/EI N HMI 10" (30/04/2025)
Con accessorio INDIPENDENT RECORDER comparivano 2 Nanodac > Sistemato (05/05/2025) P.P.
Con accessorio SET UP INDIPENDENT RECORDER compariva sonda PT100 con cavo siliconico > Sostituito codice I09944C con codice I04071 (05/05/2025) P.P.
Sostituzione codici per passaggio da Metalwork a SMC (05/05/2025) P.P.
Aggiunto a menu, la selezione se PREDISPOSIZIONE o presenza CONVEYOR - Aggiunto kit BUMPER (31/07/25)BG.
Modificato formula su codice 
SteelcoData è uno standard dal 2023 > Rimossi dal 1° livello i relativi componenti, aggiunti negli assiemi QE (05/05/2025) P.P.
Aggiunto 1xI23095 con accessorio o predisposizione INDIPENDENT RECORDER (05/05/2025) P.P.
Tolta formula per codice I26795 (H9025280A) > Viene inserito direttamente nei BM versione N (08/05/2025) P.P.
Formula errata per assieme QE pompa remotata H9025349A > Sistemato (08/05/2025) P.P.
Rimosse formule per codici H9024598A, I23866 e I22569 (accessorio 4D sensor) > non usati, già inclusi nel cablaggio rapido Covi (09/05/2025) P.P.
Rimosse formule per codici H9024856A e I26858 (prolunghe sonde PT1000) > non più necessari con sonde da 5m (09/05/2025) P.P.
Mancava codice quadro elettrico potenza per G2 H 12U, veniva selezionato quello per le 15U-18U ma la componestistica è diversa > Inserito H9025396 (19/05/2025) P.P.
Per G2 H versione "I" veniva selezionato il quadro elettrico versione "E, EV, EI" > Aggiunti quadri elettrici H9025397A, H9025398A, H9025399A, H9025400A, H9025401A, H9025402A, H9025403A, H9025404A per versione "I" (19/05/2025) P.P.
Per G2 revisionato assiemi e disegni (richiesta rif. "Miglioramento continuo" punti 69-70-73-74-75-76-78-87-88, più vari aggiornamneti di distinte) - H0299094C -->D, H0299156E-->F, H0286700D-->E, H0299098C-->D, H0299091D-->E, H5069800E-->F, H5071993D-->E, H4097200C-->D, H0299387C-->D, H0299402B-->C, H2164691A-->B, H2164961A-->B, H0299015B-->C, H0299020B-->C, H0299019B-->C, H0299023C-->D, H0299022C-->D, H0299014B-->C. (20/06/2025 - B.M.)
Per G2 revisionata assiemi e disegni (rif. Bertolini) H0299016A-->B, H0299021A-->B, H0299024B-->C, H0286200C-->E (aggiornato distinta, sostituito da H0300071E), H0300071D-->E, H7072010B-->C, H0300935A-->B, H0300937A-->B, H0301093A-->B, H0301094A-->B, H0301123A-->B sostituisce H0299381D, H0301124A-->B sostituisce H0299380D  (24/07/2025 - B.M.)
Per G2 Slim versione EI modificate formule in modo da selezionare assieme resistenze serie SC che prevede il cavo 500mm più lungo. Essendoci il tubo per l'ingresso del vapore industriale in prossimità del lato SX del carter resistenze, è necessario effettuare l'ingresso cavi sul lato DX del carter ma capovolgendo il quadro elettrico per il trasporto i cavi risultavano corti. (18/06/2025) P.P.
Sostituzione degli assiemi BM a seguito dell'introduzione del progetto MES. (23/06/2025) P.P.
Aggiunti cablaggi Covi per box conveyor e accessori esterni QE3 (25/06/2025) P.P.
AggiuntI codici assieme H0*** box conveyor (25/06/2025) P.P.
Aggiornate revisioni schema elettrico per Slim e H da "Q" a "R" e per SC da "D" a "E" (10/07/20258) P.P.
Aggiornate revisioni schema pneumatico per Slim e H da "D" a "E" (10/07/20258) P.P.
Aggiunta indicazione schema elettrico per box conveyor (10/07/2025) P.P.
Modificato formula su codice H2165836B (Usciva sempre e non solo con le SC) 25/07/25 B.G.
Per accessorio UPS eliminati singoli codici e aggiunto assieme. Si elimina inoltre la scatola Gewiss e si aggiunge una staffa a misura (25/07/2025) P.P.
Aggiunto assieme H0301358A (per versione pompe remotate in colonna) ed eliminato i pz singoli che lo componevano (31/07/25 -  S.M.)
Revisionato e aggiornato H0299110D-->E, H0264500E-->F, H0300936A-->B, H0300935B-->C, H0299094D-->E  (08/08/2025 B.M.)
Aggiunto supporto scatola bumpers H2166365A (02/09/25 BG)
Aggiunti assiemi per predisposizione conveyors (04/09/2025) P.P.
Gruppi pompa delle VS8/10/12 +VS6/9H sostituito pompa I22832 con Speck VZ75 - H0300936B->H0301094B;H0300935C->H0301093B; H0264500F->H0300206C (BG 05/09/25)
Aggiunto lingua: TURCO (Richiesta di Loris Bellon 22/09/2025)
Aggiunto lingua: LITUANO (Richiesta di Loris Bellon 01/10/2025)
Codice 400026 sostituito con 054705400 (24/10/2025) P.P., 3:1248/25, 4:2025-09-18 00:00:00; Zeile 17: 1:16, 2:Inserito 4D SENSOR NEW 2025 su SLIM + H e relative Predisposizioni - (I23308->H0301446A; H0298995A->H0301432A; H0299492A->H0301433A; H0299092A->H0301437A; H0299936A->H0301438A; H0299490A->H0301439A)
Variato formule e qtà per codice H2164775 (uscivano qtà errate con le VS G2 SC)
Per versione 380/60hz aggiunto codice della pompa da togliere I23159 -> I22832 (togliere)
Aggiunto nota aggiuntiva sulle connessioni USB o ethernet a pannello frontale -> NON USARE
Revisionato il cod. H0301190 da "A" a "B"
Revisionato cod. H0300548 da D a E (cambiato dado in gabbia da M5 a M6) M.S 03/11/2025
Revisionato cod. H0300206C-->D, H0301391A-->B (09/09/2025 - M.B.)
Revisionato cod. H5069500D-->E, H5068100C-->D, (rif. punti 103 e 114 miglioramento continuo 05/11/2025 - M.B.)  
Aggiunto cod. P4382246039 -STAFFA PER PANNELLO REMOTATO CONVEYOR - ( 04/11/2025 - M.B.) 
Creato nuovo codice H0301528A sotituisce H2165462C revisionato in -->D (Rif. punto141 miglioramento continuo 07/11/2025 - M.B.)
Aggiunto pompa olio cod. H02301499A e cod. H0301498A per VS 18H  L.T.
Aggiunto cod. H0301512A (scarico camera pompa olio) e cod. H0301522A (scarico camera con guarniz. aria) per VS 18H   L.T.
Aggiunto cod. H0301500A (semi telaio generatore con Ecovac) per VS 18H  L.T.
Revisionato cod. H0299179B-->C L.T.
Aggiunto H2166419A (solo per vers. pompa olio VS6) (M.S. 10/11/25)
Tolto a primo livello I20984 - errore / obsoleto (BG)
Per G2 Slim quadro ribaltabile (versione smontabile) necessari cablaggi resistenze più lunghi >>> usati medesimi assiemi delle G2 SC che hanno il cavo 0,5m più lungo (28/11/2025) P.P., 3:1622/25, 4:2025-11-18 00:00:00; Zeile 18: 1:17, 2:Variato formule imballi SC (H8009309A; H8009310B; H8009311B; H8009312A; H8009313A) per integrare versione "SMONTATA". Aggiunto H8009623A per VS 12 SC SMONTATA.    L.T.
Aggiunto le gabbie come opzione di imballo (H8009379A; H8009348A; H8009380A; H8009355A; H8009384A; H8009362A; H8009386A; H8009368A; H8009391A; H8009471A; H8009477A; H8009482A; H8009486A; H8009490A; H8009521A; H8009536A; H8009542A; H8009549A; H8009563A; H8009628A)   L.T.
Revisionato cod. H0300090C(assieme telaio tetto vs8); H0300632C (telaio vs8); H0298929C (assieme basamento) aggiunto forature per consentire Smontaggio per VS 8 SC  L.T.
Revisionato palo cod. H2164775E (per consentire opzione smontaggio G2 SC) e variata quantità per VS 8 SC  L.T.
Revisionata piastra supporto Q.E. cod. H2165393C; H2165711B  (per consentire opzione smontaggio G2 SC)  L.T.
Aggiunta staffa cod. H2166421A per quadro smontabile VS SC  L.T.
Aggiornato distinte H0301093B-->C;H0301094B-->C;H0300206D-->E;H0301124C-->D;H0301123C-->D (M.B. - 03/12/2025)
Aggiornato distinte H5068100D-->E; H5069500E-->F Creati nuovi codici H5072773A e H5072775A (M.B. - 02/02/2026)  
Aggiornato distinte H0298871B-->C; H0286700E-->F; H0299094E-->F; H0299095A-->B; H0299138A-->B; H0299156F-->G.  (Creati nuovi Flexible Hose, rif. EC) I28933-I28934-I28935, su indicazioni di Bertolini e Palmieri  (M.B. - 12/02/2026)
Revisione di codici (rif. punto 147 miglioramento continuo) H2164887C-->D agg. aperture passaggio cavi; H2165067A-->B agg. aperture passaggio cavi; H2165071A-->B agg. lunghezza. 
Agg. Cartigli e allineato codici a disegno come AS400: H2165072A; H2165069A; H2165074A; H2165068A (M.B. - 18/02/2026)
Agg.distinte, (rif. Punto 42 Cambio posizione termostati su torre di raffreddamento). H0264700E-->F; Nuovo codice H2166431A; H0299143D-->E; agg. H0299148E; H0264600F-->G; agg.H0301124D; H0299382D-->E; H0299378D-->E;
H0299383D-->E; agg. H0299376E. (M.B. 24/02/2026)
Agg. distinta H0264400E-->F eliminato nipplo curva di scarico (M.B. 02/03/2026)
Agg. grafico H0264800A contiene H4087200B-->C aumentata scanalatura (M.B. 02/03/2026)     
Aggiunto nota a configuratore che il BARCODE da ambo i lati non è previsto a listino
Aggiunto opzione Isolamento acustico (cod. kit pannelli H3016608B; H3016624A; H3016625A; H3016627A, H3016628A; H3016618A; H3016619A; H3016620A; H3016621A; H3016622A; H3016623A; H3016595B; H3016617B; H3016629A; H3016630A; H3016631A; H3016632A) L.T.
Revisionato i 2 assiemi gruppo pompa olio - H0301077B--> C   H0301079B--> C   (revisionato sottoassiemi H0301052A--> B  H0301053B-->C) S.M. 11/02/2026   
Revisionato assiemi tetto VS 4 SC (H0300082A-->B e H0300630A-->B). Modificato posizione inserti causa interferenza. L.T.
Revisione nuova del 4D Sensor (nuova testa in alluminio + case nero + sede chiave su clamp) H0301446C  BG 25/02/26
Revisionato gruppo scarico camera per VS 18H Ecovac (H0301512A --> H0301512B) L.T.
Aggiunto nuovo gruppo torre di raffreddamento VS 18H Ecovac (H0301591A)  L.T.
Revisionati gruppi pompa olio per VS 18H (H0301498A --> H0301498B  ; H0301499A --> H0301499B) (apportati aggiustamenti al piping)  L.T.
Aggiornata la versione software dopo approvazione EC. 2.01.29  BG
Revisionato assiemi e lamiera pannello HMI per aumetare intaglio cerniera ed evitare interferenza durante chiusura (H0300035B; H0299620C; H0300111B; H0299899C; H0300210B; H0299626C; H0300211B; H0299900C; 
Revisionato i 2 assiemi gruppo pompa olio - H0301077C--> D   H0301079C--> D  (cambiato i codici delle pompe con codici H) L.T.
Revisionato TELAIO TETTO VS 8 G2 (ADS) cod. H0300158E (sono stati aggioranti omega per G2 SC per opzione smontaggio q.e.) L.T.
Revisionato gruppo INGRESSO VAPORE CAMERA cod. H5068100F (tolta cofigurazione SX e aggiunto isolante su tubo flessibile) L.T.
Revisionato basamento VS6 + guide pompa (H0298937B - H2164805B aggiunto asole per pompa olio) M. S., 3:285/26 -  26I1210FS119, 4:2026-03-13 00:00:00; Zeile 19: 1:18, 2:Inserito pannelli HMI remotati LC/LP per G2 SC (H0301628A; H0301629A; H0301630A; H0301631A)  L.T.
Revisionato assieme scarico intercapedine - tolto gomito (H5071957B->C  H5067900C->D) M.S. 11/03/26
Aggiunto assieme Gruppo pompa con FT Belimed solo per VS 6/1 slim ed SC e VS 6/2 Slim ed SC (H0301619A) M.S. 11/03/26
inserito assiemi nuovi scarico camera e intercapedine per vers. VS6 con fascio tubiero (H0301648A; H0301652A; H0301651A) M.S. 16/03/26
Revisionato staffa per trassporto q.e. G2 SC (H2166421B) per evitare interferenza con inserti  su tetto L.T.
Revisionato pannelli tetto G2 SC (H2166421B; H4100969B; H4100970B; H4100971B; H4100972B; H4100973B; H4100974B; H4100975B; H4100977B; H4100978B; H4100980B; H4100981B; H4100982B; H4100984B; H4100985B; H4100986B; H4100988B): rivisto posizionamento asole per fissaggio su tetto.  L.T.
Revisionato pannelli G2 H0299702D; H0299164D; H0299388F per aggiunta staffa mancante H4100956A (staffa per RJ45)   L.T.
Per 4D (completo e predisposizione) tolti singoli codici a 1° livello e aggiunti assiemi H9025684A e H9025685A (P.P. 17/03/2026)
Revisionato staffa supporto blocco Q.E. H2165705C per aggiunta fori per consentire doppio posizionamento del pistoncino a molla. L.T.
Revisionati gruppi pompa olio per VS 18H (H0301498B --> H0301498C  ; H0301499B --> H0301499C) (apportati aggiustamenti al piping)  L.T.
Revisionato gruppo torre di raffreddamento VS 18H Ecovac (H0301591A --> H0301591B) (apportati aggiustamenti al piping) L.T
Revisionato piping "Utenza softened water" cod. H5072272 per utilizzo con configurazione ECOVAC  L.T
Creato nuovo gruppo H5072791 (UTENZA SOFTENED WATER ECOVAC (+PS70) - VS G2) per configurazione ECOVAC  L.T.
Revisionato basamento VS6 (H0298937B -> "C"  H2164805B -> "C") M.S. 23/03/26 
Revisionato basamento VS8 (H0298929C -> "D"  H2152300D -> "E") M.S. 23/03/26
Revisionato basamento VS12 (H0298864B -> "C"  H2152500D -> "E") M.S. 26/03/26
Revisionato basamento VS10 (H0298944B -> "C"  H2164813C -> "D") M.S. 27/03/26
Aggiunto assieme Gruppo pompa con FT Belimed solo per VS 12/1 slim ed SC e VS 12/2 Slim ed SC (H0301664A) M.S. 26/03/26
Revisionato scarico camera VS8-10-12 (H5068300E-> "F")  M.S. 27/03/26
Rev. disegni aggiunto cavo di messa a terra Gr. pompa vuoto G2: H0300934A-->B; H0300933A-->B; H0300935C-->D; H0300936B-->C; H0300937B-->C; H0300939A-->B; H0264400F-->G; H0299110E-->F.  Punto 158 Migl. Cont.(M.B. 25/03/2026)
Sostituzione staffa supporto cablaggio da Zeta 2 " a COVI. Revisione agg. disegni: H0299685B-->C; H0299690B-->C; H0299689B-->C; H0299692B-->C; H0299688B-->C; H0299691B-->C; H0299695B-->C; H0299696B-->C; H0299150B-->C; H0299853B-->C; H0299854B-->C; H0299090C-->D; H0299107C-->D; H0300256A-->C H0300257A-->C; H0300258A-->C; H0300259A-->C; H0299154B-->C; H0299693B-->C; H0299694B-->C; H0300250A-->C; H0300251A-->C; H0300253A-->C; H0300254A-->C; Punto 163 Migl. Cont. (M.B. 26/03/2026)    
Emissione codici nuovi con supporto cablaggi da Zeta 2 a COVI. H0301004A-->B; H0301007A-->B; H0301006A-->B; H0301001A-->B NB: la versione A non è mai stata caricata in AS400, ma a CAD la gestione è già in B (M.B. 26/03/2026)
Revisionato H2165071B-->C aggiornato lunghezza, emissione H2166458A a completamento del Punto 147 Migl. Cont. (M.B. 26/03/2026)
Inserito supporto H0301611A per scarico camera VS H  L.T. (27/03/2026)
Inserita revisione del User Manual 2.1.1, 3:439/26 - 26I1210GC162, 4:2026-04-20 00:00:00

### 00_INPUT Documents/Variant Configurator G2.xlsm · Estrazione assorbimenti ele.

9 Zeilen × 23 deklarierte Spalten. 

Erkannte Kopfzeilen (mehrere bei Formularen/Teilbereichen): Zeile 1: 1:Macchina, 2:Unità, 3:Versione, 4:Serie, 5:Conf. vapore, 6:Pompa vuoto, 8:Modello completo, 9:Tensione, 10:Frequenza, 11:Potenza assorbita, 12:Corrente assorbita, 13:Fattore di potenza cosφ, 14:Check, 16:SA…, 17:VS…, 19:Descrizione conf. Vapore, 20:Sigla, 22:Calcoli effettuati

### 00_INPUT Documents/Variant Configurator G2.xlsm · Power Consump. 400V 50Hz 3~+PE

229 Zeilen × 20 deklarierte Spalten. 

Erkannte Kopfzeilen (mehrere bei Formularen/Teilbereichen): Zeile 4: 1:Unità
Unit, 2:Tensione [V]
Voltage [V], 3:Frequenza [Hz]
Frequency [Hz], 4:Potenza assorbita [kW]
Input power [kW], 5:Corrente assorbita [A]
Current input [A], 6:Fattore di potenza cosφ
Power factor cosφ, 8:Potenza attiva [W]
Active power [W], 9:Potenza reattiva [var]
Reactive power [var], 10:Potenza apparente [VA]
Apparent power [VA], 11:Pompa vuoto
Vacuum pump, 12:Q.tà
Q.ty, 13:Pompa acqua
Water pump, 14:Q.tà
Q.ty, 15:Resistenze gen. vapore
Steam gen. heaters, 16:Q.tà
Q.ty, 17:Resistenza olio
Oil heater, 18:Q.tà
Q.ty, 19:Alimentatore 24Vdc
24Vdc power supply, 20:Q.tà
Q.ty

### 00_INPUT Documents/Variant Configurator G2.xlsm · Power Consump. 380V 60Hz 3~+PE

229 Zeilen × 20 deklarierte Spalten. 

Erkannte Kopfzeilen (mehrere bei Formularen/Teilbereichen): Zeile 4: 1:Unità
Unit, 2:Tensione [V]
Voltage [V], 3:Frequenza [Hz]
Frequency [Hz], 4:Potenza assorbita [kW]
Input power [kW], 5:Corrente assorbita [A]
Current input [A], 6:Fattore di potenza cosφ
Power factor cosφ, 8:Potenza attiva [W]
Active power [W], 9:Potenza reattiva [var]
Reactive power [var], 10:Potenza apparente [VA]
Apparent power [VA], 11:Pompa vuoto
Vacuum pump, 12:Q.tà
Q.ty, 13:Pompa acqua
Water pump, 14:Q.tà
Q.ty, 15:Resistenze gen. vapore
Steam gen. heaters, 16:Q.tà
Q.ty, 17:Resistenza olio
Oil heater, 18:Q.tà
Q.ty, 19:Alimentatore 24Vdc
24Vdc power supply, 20:Q.tà
Q.ty

### 00_INPUT Documents/Variant Configurator G2.xlsm · Technical Spec.  400V 50Hz

22 Zeilen × 14 deklarierte Spalten. 

Erkannte Kopfzeilen (mehrere bei Formularen/Teilbereichen): Zeile 4: 1:Descrizione utenza
User description, 2:Descrizione articolo
Item description, 3:Codice articolo
Item number, 4:Monofase, bi/trifase
1-phase, 2/3-phases, 5:Tensione [V]
Voltage [V], 6:Frequenza [Hz]
Frequency [Hz], 7:Potenza nominale [kW]
Rated power [kW], 8:Corrente assorbita [A]
Current input [A], 9:Fattore di potenza cosφ
Power factor cosφ, 10:Rendimento %
Efficiency %, 11:Potenza attiva [W]
Active power [W], 12:Potenza reattiva [W]
Reactive power [W], 13:Potenza apparente [VA]
Apparent power [VA], 14:Sfasamento [deg]
Phase shift [deg]

### 00_INPUT Documents/Variant Configurator G2.xlsm · Technical Spec.  380V 60Hz

23 Zeilen × 14 deklarierte Spalten. 

Erkannte Kopfzeilen (mehrere bei Formularen/Teilbereichen): Zeile 4: 1:Descrizione utenza
User description, 2:Descrizione articolo
Item description, 3:Codice articolo
Item number, 4:Monofase, bi/trifase
1-phase, 2/3-phases, 5:Tensione [V]
Voltage [V], 6:Frequenza [Hz]
Frequency [Hz], 7:Potenza nominale [kW]
Rated power [kW], 8:Corrente assorbita [A]
Current input [A], 9:Fattore di potenza cosφ
Power factor cosφ, 10:Rendimento %
Efficiency %, 11:Potenza attiva [W]
Active power [W], 12:Potenza reattiva [W]
Reactive power [W], 13:Potenza apparente [VA]
Apparent power [VA], 14:Sfasamento [deg]
Phase shift [deg]

### 00_INPUT Documents/Variant Configurator G2.xlsm · Lista Opzioni

55 Zeilen × 24 deklarierte Spalten. 

Erkannte Kopfzeilen (mehrere bei Formularen/Teilbereichen): Zeile 3: 10:note Gianni, 20:45, 21:- Bertolini / Bellon, 22:identificare nel Configuratore  i codici che entrano come assiemi nei codici colonna B; Zeile 5: 9:VS080G20006, 10:fatto prova con note "da sottrarre", 15:VS080G20038, 20:46-48, 21:- Bertolini / Bellon, 22:identificare nel Configuratore  i codici che entrano come assiemi nei codici colonna I; Zeile 8: 2:VS080G20024, 3:Acoustic signal for "End cycle" and in case of alarms, 9:VS080G20009, 22:1) Creare codici Phantom (tipo ciclo a prioni, no db/no ciclo) da inserire in scheda di produzione / conferma d'ordine / fatturazione per soddisfare MOMENTANEAMENTE commerciale Steelco; Zeile 9: 2:VS080G20025, 3:UPS, 9:VS080G20011, 10:mancano assiemi remotati su configuratore, 22:2) Creare DISTINTA COMMERCIALE in AS400, dove andremo a codificare con codici di listino, la MACCHINA STD + OPTIONAL ossia ->; Zeile 10: 2:VS080G20026, 3:Potential free contacts for alarms, 4:sono sempre presenti nel Quadro elettrico, 9:VS080G20012; Zeile 16: 2:VS080G20034, 3:Disassembling for shipment VS G2, 9:VS080G20021, 10:manca versione remotata su LC, 19:Cosa, 20:Codice, 21:Prezzo, 23:Distinta di produzione; Zeile 21: 9:VS080G20016, 10:Set up for 4DIR SENSOR - predisposition for future installation, 20:e questa spaccatura dovrà essere riportata in fattura / Conferma d'ordine, 23:- componente A, 24:300; Zeile 29: 3:i codici che entrano come assiemi nei codici colonna I; Zeile 37: 2:Le macchine sono sempre a VAPORE, 19:(in pausa), 20:Bellon -> creare in anagrafica i codici VS commerciali che avranno TP 0,  esclusione pianificazione, come ->; Zeile 53: 22:3 digit sono il modello (V/H e taglia); Zeile 54: 21:Codice Vendita, 22:Codice configurazione

### 00_INPUT Documents/Variant Configurator G2.xlsm · Progetto

31 Zeilen × 5 deklarierte Spalten. 

Erkannte Kopfzeilen (mehrere bei Formularen/Teilbereichen): Zeile 8: 2:1- Arrivare tramite scelte a identificare un prodotto e il suo codice (SA080PE_0001 - macchina configurata venduta); Zeile 9: 2:2- Correlare scelte commerciali (macchina + opzioni std + opzioni addizionali) a codici di produzione interni;; Zeile 14: 1:1, 2:Creazione codici Opzioni Addizionali, da inserire in conferma d'ordine e fatturazione attiva

Codici con tipo parte 2, no Distinta Base, no cicli -> codici che verranno versati e fatturati (no costo, si prezzo). Gestione come la versione 1, 3:Loris Bellon, 4:01/01/2021 - 31/03/21, 5:Da usare fino a Marzo 2021 - poi avranno distinta + cicla; Zeile 16: 1:3, 2:Implementazioni distinte macchina nuda + ciclo dei codici optional std + optional listino.
Diventeranno codici con tipo parte 2, con distinta base, cicli => avranno costo e prezzo.

La macchina completa configurata avrà una distinta generale composta da macchina nuda + componenti std + componenti listino, 3:Loris Bellon (attività in AS400) + Esterno?
Gianni Bertolini (indicazione contenuti)
Cicli di lavoro (rilevazione tempi - esterno?), 4:Inizio 15/01/2021, 5:Macchina nuda (basamento, telaio, … comune a tutte le macchine della stessa grandezza)

Supporto a Loris Bellon per attività di inserimento in AS400.; Zeile 17: 1:4, 2:Definizione macchina configurata - quali sono le variabili da configurare per identificare una macchina voluta dal cliente?

Prevedere anche dei campi vuoti, per eventuali opzioni aggiuntive.

Variabili file "Configuratore" + Listino. Queste scelte vanno poi riportate in AS400., 3:Gianni Bertolini
Loris Bellon
Commerciale Steelco (?), 4:Inizio 31/03/2021, 5:Oggi, l'ordine che arriva non è totalmente dettagliato e non consente di lanciare in produzione la macchina in tempi brevi. 
Dopo ordine, scambio di email….e arrivo a definire la macchina.; Zeile 18: 1:5, 2:Definire flusso di domande per configurare la macchina e identificare codice configurato.
Propedeutico che sia affrontato il punto 4., 3:Gianni Bertolini
Amilcare Ziliani, 4:Inizio 15/01/2021, 5:Come test fino a quando affrontiamo il punto 4.
Usiamo come test SA060PE_0001 - 0002- 0003; Zeile 20: 1:7, 2:Scheda di produzione dovrà riportare i codici optional std + codici optional addizionali.

Conferma d'ordine dovrà riportare; Zeile 28: 2:C’è da capire come costruire in AS i codici (distinta base + ciclo) dei componenti “standard” + opzioni del listino (abbiamo già identificato cosa si dovrebbe fare, ma va condiviso e approvato);; Zeile 29: 2:C’è da capire cosa vogliamo che esca nella scheda di produzione e nelle conferme d’ordine verso cliente.; Zeile 31: 2:2. Una volta affrontato il progetto e capito quale strada prendere, occorre evidenziare le risorse per la costruzione del modello (persone interne/stagisti/interinali) + risorse esterne = GAM/Amilcare.

### 00_INPUT Documents/Variant Configurator G2.xlsm · Configurato - Confi(Gipros)

37 Zeilen × 13 deklarierte Spalten. 

Erkannte Kopfzeilen (mehrere bei Formularen/Teilbereichen): Zeile 6: 2:Nel configuratore vengono impostati i modelli che si possono costruire e che dipendono da:; Zeile 11: 1:Gruppo, 2:Modello - Descrizione, 7:Base, 9:Vert / Orr, 10:Gruppo, 11:Scelta2, 12:Scelta3, 13:Scelta4

### 00_INPUT Documents/Variant Configurator G2.xlsm · Configuratore commerciale

67 Zeilen × 113 deklarierte Spalten. 

Erkannte Kopfzeilen (mehrere bei Formularen/Teilbereichen): Zeile 1: 15:MODELS, 19:Vessel Materials (Chamber, Jacket), 22:Chamber and doors finishing, 25:Input Electric Voltage, 28:VERSION, 31:Chamber gaskets inflated by, 34:Water saving system, 37:GRUPPO GENER. VUOTO, 40:Pressure reducer for, 43:Air Tests, 46:Steam Quality Tests, 49:Degassing system for process water, 52:Product loading system - predisposed for, 55:Blow off lines of the safety valves collected, 58:Technical area's gauges set + door closing warning buzzer (C14), 61:Extra paneling, 64:Disassembling for shipment, 67:Stainless steel base tray for water dripping containment, 70:Floor anchoring, 73:FREE FIELD, 76:Potential free contacts for alarms, 79:Operating Panels HMI, 82:UPS - Uninterruptible power supply, 85:Predisposed for STEELCODATA, 88:REGISTR. INDIP. (C14), 91:RFID, 94:Barcode handscanner, 97:AUTOSTART, 100:CICLO PRIONI, 103:FREE FIELD, 106:Automatic blow down, 109:External connections, 112:HMI Language; Zeile 2: 15:VS 4/1 G2 - Single door, 16:001, 19:Chamber AISI 316 / Jacket AISI 304 (STD), 20:0, 22:Satin finishing (STD), 23:0, 25:400V 50Hz (STD), 26:0, 28:(V) Clean steam functioning (STD), 29:0, 31:Steam (STD), 32:0, 34:ECO 1 (STD), 35:1, 37:Vacuum pump (STD), 38:1, 40:Not required (STD), 41:0, 43:Not required (STD), 44:0, 46:Not required (STD), 47:0, 49:Not required (STD), 50:0, 52:Not required, 53:0, 55:Without any connection, 56:0, 58:Not required (STD), 59:0, 61:Not required (STD), 62:0, 64:Not required (STD), 65:0, 67:Not required (STD), 68:0, 70:Not required (STD), 71:0, 73:ø63 (STD), 74:0, 76:Not required (STD), 77:0, 79:STD - Loading Side 7" - Unloading Side 7" (if present), 80:0, 82:Not required (STD), 83:0, 85:Not required (STD), 86:0, 88:Not required (STD), 89:0, 91:Not required (STD), 92:0, 94:Not required (STD), 95:0, 97:Not required (STD), 98:0, 100:Not required, 101:0, 103:NO (STD), 104:0, 106:Not required (STD), 107:0, 109:Not required (STD), 110:0, 112:English (STD), 113:0; Zeile 3: 15:VS 4/2 G2 - Double door, 16:002, 19:Chamber AISI 316 / Jacket AISI 316 (OPT), 20:1, 22:Polish finishing (OPT), 23:1, 25:400V 60Hz, 26:1, 28:(E) Electrical functioning, 29:1, 31:Compressed air (available only when combined with 4D sensor), 32:1, 34:ECO 2 (connection to closed loop chilled water system required), 35:2, 37:Remoted vacuum pump, 38:4, 40:Clean steam ("V", "E/V" version), 41:1, 43:4D Sensor, 44:1, 46:Pipework for testing (in compliance with EN 285), 47:1, 49:Yes (OPT), 50:1, 52:Loading rack (only Internal rails - STD), 53:1, 55:Above, 56:1, 58:Yes (OPT), 59:1, 61:Right and left side paneling (+ roof ONLY in H Series), 62:1, 64:Total width reduced to 950mm (only VS H Series), 65:1, 67:Yes (OPT), 68:1, 70:Yes (OPT), 71:1, 73:ø100 (STD only for Russia), 74:1, 76:Yes (OPT), 77:1, 79:OPT - Loading Side 10" - Unloading Side 7" (if present), 80:1, 82:Yes (OPT), 83:1, 85:Yes (OPT), 86:1, 88:Set up for independent recorder, temperature and pressure probes, 89:1, 91:Loading Side, 92:1, 94:Loading Side, 95:1, 97:Yes (OPT), 98:1, 100:Yes (STD), 101:1, 103:DO NOT USE, 104:1, 106:Yes (OPT), 107:1, 109:USB, 110:1, 112:Italian, 113:1; Zeile 4: 15:VS 6/1 G2 - Single door, 16:003, 19:Chamber AISI 316Ti / Jacket AISI 316Ti (OPT), 20:2, 25:230V 50Hz, 26:2, 28:(I) Indirect steam functioning, 29:2, 37:Performance vacuum pump (Only VS 10,12-VS9H,15H), 38:5, 40:Indirect steam ("I" , "E/I" version), 41:2, 44:2, 46:NCG, 47:2, 52:Sliding Internal trays (Only for VS4/6), 53:2, 55:Below (STD), 56:2, 61:Lateral side and back paneling (ONLY in 1 door models), 62:2, 64:Total width reduced to 915mm (only VS H Series), 65:2, 79:OPT - Loading Side 7" Remoted on conveyor - Unloading side 7" (if present), 80:2, 88:Independent recorder with temperature and pressure probes and display, 89:2, 91:Unloading Side, 92:2, 94:Unloading Side, 95:2, 109:ETHERNET, 110:2, 112:German, 113:2; Zeile 5: 15:VS 6/2 G2 - Double door, 16:004, 25:230V 60Hz, 26:3, 28:(E/V) Combined functioning: Electrical/Clean steam, 29:3, 37:Remoted Performance vacuum pump, 38:6, 43:Air Detector Automatic, 44:3, 46:Pipework EN285 + NCG, 47:3, 52:HUPFER trolleys (only internal rails, available only when combined with aut.conveyor, H series only), 53:3, 64:Total height reduced to 1950 mm (only VS Series), 65:3, 79:OPT - Loading Side 7" + Unloading Side 7" Remoted on conveyor, 80:3, 91:Loading + Unloading Side, 92:3, 94:Loading + Unloading Side, 95:3, 109:USB + ETHERNET, 110:3, 112:French, 113:3; Zeile 7: 15:VS 8/2 G2 - Double door, 16:006, 31:NOT Passivated Boiler WITHOUT Visual water level check (STD), 32:0, 43:4D + Air Detector Automatic, 44:5, 52:ATS Steelco (not available at the moment), 53:5, 79:OPT - Loading Side 10" + Unloading Side 7" Remoted on conveyor, 80:5, 112:Spanish, 113:5; Zeile 8: 15:VS 10/1 G2 - Single door, 16:007, 31:NOT Passivated Boiler WITH Visual water level check, 32:1, 43:predisposition for 4D Sensor, 44:6, 52:Automatic LOADING (or Easy Load aut. Loading System), 53:6, 79:OPT - Loading Side 7" - Unloading Side 10", 80:6, 112:Danish, 113:6; Zeile 9: 15:VS 10/2 G2 - Double door, 16:008, 31:Passivated Boiler WITHOUT Visual water level check, 32:2, 52:Automatic UNLOADING (or Easy Load aut. Unloading System), 53:7, 79:OPT - Loading Side 10" - Unloading Side 10", 80:7, 112:Slovenian, 113:7; Zeile 10: 15:VS 12/1 G2 - Single door, 16:009, 31:Passivated Boiler WITH Visual water level check, 32:3, 52:Autom. LOADING & UNLOADING (or Easy Load aut. Loading & Unloading System), 53:8, 79:OPT - Loading Side 7" - Unloading Side 7" Full Capability, 80:8, 112:Chinese, 113:8; Zeile 32: 14:DESCRIPTION, 15:SELECTION, 17:NOTE; Zeile 38: 14:Optional Steam Generator (Only E,I,EV,EI Version), 15:Passivated Boiler WITHOUT Visual water level check, 16:2; Zeile 41: 14:Vacuum Generation Group, 15:Performance vacuum pump (Only VS 10,12-VS9H,15H), 16:5, 17:CHOICE NOT ALLOWED; Zeile 60: 14:Barcode handscanner, 15:Not required (STD), 16:0; Zeile 61: 14:Autostart function option, 15:Not required (STD), 16:0, 26:Tipo parte, 27:Descrizione, 28:Make / Buy

### 00_INPUT Documents/Variant Configurator G2.xlsm · costi

5347 Zeilen × 8 deklarierte Spalten. 

Erkannte Kopfzeilen (mehrere bei Formularen/Teilbereichen): Zeile 4: 1:Nr., 2:Nr. parte, 3:Rev, 4:Codice completo, 5:Descrizione, 6:QTÀ, 7:PDF, 8:DXF; Zeile 37: 1:5.4, 2:H5009500, 3:A, 4:H5009500A, 5:CUNEO DI CHIUSURA  PER CONNESSIONE TEST TERMOMETRICO RICAVATO DA RETTIFICATO TONDO DIAM. 50 mm, 6:1, 7:H5009500A, 8:H5009500A; Zeile 76: 1:7.17, 2:H2154900, 3:B, 4:H2154900B, 5:FLANGIA SUPPORTO CUSCINETTO MOVIMENTAZIONE PORTA VS+, 6:1, 7:H2154900B, 8:H2154900B; Zeile 109: 1:7.50, 2:I23101, 4:I23101, 5:CUSCINETTO 61802 2RS SKF, 6:4, 7:I23101, 8:I23101; Zeile 111: 1:7.52, 2:I24555, 4:I24555, 5:CUSCIN. RAD/SFE AP.6202 2Z 15X35X11, 6:1, 7:I24555, 8:I24555; Zeile 114: 1:8.1, 2:011628, 3:A, 4:011628A, 5:LIVELLO ST.RFS-1200NA KIT-FDMH56CBR, 6:2, 7:011628A, 8:011628A; Zeile 125: 1:8.5.7, 2:600789, 3:A, 4:600789A, 5:RONDELLA D.33,5X22 X CORPO SONDA, 6:1, 7:600789A, 8:600789A

### 02_Validation/Esempio VS06PES (0I14) - Scheda 640-26 - OdP 26001813.xlsx · Foglio1

691 Zeilen × 7 deklarierte Spalten. 

Erkannte Kopfzeilen (mehrere bei Formularen/Teilbereichen): Zeile 3: 1:Lv, 2:Padre, 3:seq., 4:Figlio, 5:UM, 6:Qta, 7:Tp; Zeile 77: 1:.2, 2:H0301357A, 3:10, 4:ASSIEME SONDE LIVE, 5:NR, 6:1, 7:0; Zeile 78: 1:..3, 2:H0299574A, 4:GR.SONDA LIV. GENE, 5:NR, 6:1, 7:2; Zeile 79: 1:...4, 2:H2165343A, 4:TONDINO LIVELLO BA, 5:NR, 6:1, 7:0; Zeile 81: 1:...4, 2:I15606, 3:10, 4:SONDLIV. 3/8"M INO, 5:NR, 6:1, 7:4; Zeile 82: 1:..3, 2:H0301354A, 4:GRUPPO SONDA LIVEL, 5:NR, 6:1, 7:2; Zeile 83: 1:...4, 2:H2166328A, 4:TONDINO LIVELLO BA, 5:NR, 6:1, 7:0; Zeile 85: 1:...4, 2:I15606, 4:SONDLIV. 3/8"M INO, 5:NR, 6:1, 7:4; Zeile 183: 1:..3, 2:I23101, 3:10, 4:CUSCINETTO 61802 2, 5:NR, 6:12, 7:4; Zeile 206: 1:..3, 2:I08000, 3:10, 4:CUSTOD.FISSA ANGOL, 5:NR, 6:2, 7:4

### 02_Validation/VS04NES_0023.xlsx · Foglio1

526 Zeilen × 8 deklarierte Spalten. 

Erkannte Kopfzeilen (mehrere bei Formularen/Teilbereichen): Zeile 3: 1:Livello, 2:Codice articolo, 3:Sequenza, 4:Descrizione, 5:U.M., 6:Quantità, 7:Tipo parte

### 02_Validation/VS08PVD_0I03.xlsx · BOM_RESULT

1086 Zeilen × 24 deklarierte Spalten. 

Erkannte Kopfzeilen (mehrere bei Formularen/Teilbereichen): Zeile 10: 1:#, 2:Livello, 3:Padre, 4:Sequenza, 5:Figlio, 6:Fase asserv., 7:Descrizione, 8:CU, 9:Tp Figlio

### 02_Validation/VS08PVD_0I03.xlsx · INPUT_CONFIG

50 Zeilen × 4 deklarierte Spalten. 

Erkannte Kopfzeilen (mehrere bei Formularen/Teilbereichen): Zeile 1: 1:Campo, 2:Valore, 3:Descrizione, 4:Origine/Note; Zeile 2: 1:DerivedModelCode, 2:VS08PVD, 3:Codice modello AS400 derivato automaticamente, 4:Calcolato da taglia + alimentazione + lato tecnico/porte; Zeile 18: 1:SoftenedWaterSupplyPosition, 2:Top, 3:Top / Bottom, 4:OCL: softened water supply vacuum pump; Zeile 22: 1:SteamGeneratorGlassGauge, 2:No, 3:Yes/No, 4:OCL: Visual water level check for steam generator by glass gauge; Zeile 42: 1:BarcodeScanner, 2:No, 3:Yes/No, 4:OCL: barcode handscanner

### 02_Validation/VS08PVD_0I03.xlsx · ODP

1 Zeilen × 1 deklarierte Spalten. 

Erkannte Kopfzeilen (mehrere bei Formularen/Teilbereichen): keine verlässliche Tabellenkopfzeile; leer/Referenzliste

### 02_Validation/VS08PVD_0I03.xlsx · Distinta

459 Zeilen × 8 deklarierte Spalten. 

Erkannte Kopfzeilen (mehrere bei Formularen/Teilbereichen): Zeile 3: 1:Livello, 2:Codice articolo, 3:Sequenza, 4:Descrizione, 5:U.M., 6:Quantità, 7:Tipo parte

### G1.5 machine model.xlsx · Decodifica

10 Zeilen × 12 deklarierte Spalten. 

Erkannte Kopfzeilen (mehrere bei Formularen/Teilbereichen): Zeile 5: 2:VS, 3:030, 4:N, 5:E, 6:D, 9:Index, 10:Description, 11:Code, 12:Meaning; Zeile 6: 1:Index, 2:a, 3:b, 4:c, 5:d, 6:e, 9:a, 10:Machine Model, 11:VS, 12:Model G1.5

### G1.5 machine model.xlsx · Legenda

21 Zeilen × 2 deklarierte Spalten. 

Erkannte Kopfzeilen (mehrere bei Formularen/Teilbereichen): Zeile 1: 1:Legenda codici; Zeile 2: 1:Celle in giallo/blu = modificabili. Aggiungi o correggi i codici qui: la scheda Decodifica si aggiorna da sola.; Zeile 5: 1:Codice, 2:Significato; Zeile 14: 1:Codice, 2:Significato; Zeile 18: 1:e) Campo e) (non descritto nell'immagine); Zeile 19: 1:Codice, 2:Significato

## Dateien

| file | type | bytes | role |
| --- | --- | --- | --- |
| 00_INPUT Documents/BOM Master AND BOM multi-level OdP EXAMPLE.xlsx | .xlsx | 96073 | example_bom |
| 00_INPUT Documents/Cusano BOM grp_variant.xlsx | .xlsx | 1140834 | groups |
| 00_INPUT Documents/Historical Components OdP of G1.5.xlsx | .xlsx | 23400697 | history |
| 00_INPUT Documents/Master multi-level BOM extraction Liv8 G1.5.xlsx | .xlsx | 10075822 | master |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/21000091_21-000015_21000298.pdf | .pdf | 1429890 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/21000151_21-000038_21000388.pdf | .pdf | 868042 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/21000222_21-000061_21000644.pdf | .pdf | 1281978 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/21000308_21-000072_21000843.pdf | .pdf | 1099645 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/21000309_21-000075_21000868.pdf | .pdf | 893370 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/21000392_21-000155_21001159.pdf | .pdf | 2410374 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/21000490_21-000182_21001376.pdf | .pdf | 1359397 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/21000491_21-000183_21001382.pdf | .pdf | 1094112 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/21000546_21-000203_21001682.pdf | .pdf | 1259301 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/21000549_21-000209_21001721.pdf | .pdf | 1232213 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/21000869_21-000306_21002638.pdf | .pdf | 183494 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/21000919_21-000320_21002834.pdf | .pdf | 184868 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/21000971_21-000337_21002973.pdf | .pdf | 3371974 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/21001050_21-000370_21003219.pdf | .pdf | 1138982 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/21001053_21-000376_21003245.pdf | .pdf | 929421 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/21001187_21-000419_21003624.pdf | .pdf | 1874180 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/21001193_21-000426_21003678.pdf | .pdf | 1587739 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/21001200_21-000430_21003707.pdf | .pdf | 965564 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/21001246_21-000444_21003910.pdf | .pdf | 1273830 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/21001286_21-000453_21004013.pdf | .pdf | 1478038 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/21001294_21-000449_21004118.pdf | .pdf | 225302 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/21001373_21-000480_21004377.pdf | .pdf | 284227 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/21001393_21-000503_21004517.pdf | .pdf | 360427 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/21001394_21-000506_21004526.pdf | .pdf | 474259 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/21001397_21-000508_21004536.pdf | .pdf | 596924 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/21001443_21-000511_21004641.pdf | .pdf | 592418 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/21001449_21-000515_21004669.pdf | .pdf | 306101 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/21001505_21-000525_21004760.pdf | .pdf | 1214818 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/21001507_21-000528_21004794.pdf | .pdf | 284227 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000075_22-000022_22000186.pdf | .pdf | 428171 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000080_22-000012_22000117.pdf | .pdf | 729615 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000081_22-000013_22000135.pdf | .pdf | 641518 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000089_22-000023_22000213.pdf | .pdf | 323479 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000095_22-000029_22000252.pdf | .pdf | 636797 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000096_22-000030_22000262.pdf | .pdf | 634728 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000104_22-000031_22000278.pdf | .pdf | 1251481 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000170_22-000044_22000387.pdf | .pdf | 503296 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000227_22-000053_22000450.pdf | .pdf | 595610 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000267_22-000112_22000932.pdf | .pdf | 1175561 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000271_22-000117_22000957.pdf | .pdf | 595837 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000284_22-000118_22000988.pdf | .pdf | 1822677 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000333_22-000162_22001193.pdf | .pdf | 1484950 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000336_22-000165_22001229.pdf | .pdf | 162198 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000382_22-000174_22001287.pdf | .pdf | 427272 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000437_22-000177_22001414.pdf | .pdf | 447655 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000441_22-000178_22001409.pdf | .pdf | 563811 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000443_22-000180_22001402.pdf | .pdf | 499938 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000519_22-000225_22001587.pdf | .pdf | 693148 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000524_22-000226_22001600.pdf | .pdf | 3344818 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000580_22-000257_22001808.pdf | .pdf | 509130 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000584_22-000263_22001841.pdf | .pdf | 1926669 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000585_22-000266_22001865.pdf | .pdf | 1848476 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000589_22-000269_22001889.pdf | .pdf | 372705 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000592_22-000271_22001901.pdf | .pdf | 349528 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000593_22-000274_22001925.pdf | .pdf | 402469 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000625_22-000293_22002073.pdf | .pdf | 564341 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000664_22-000312_22002183.pdf | .pdf | 694781 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000665_22-000313_22002188.pdf | .pdf | 828336 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000672_22-000314_22002201.pdf | .pdf | 1078594 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000723_22-000344_22002410.pdf | .pdf | 880355 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000725_22-000347_22002396.pdf | .pdf | 1194849 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000754_22-000357_22002448.pdf | .pdf | 1930356 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000760_22-000360_22002467.pdf | .pdf | 445979 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000763_22-000363_22002487.pdf | .pdf | 692590 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000781_22-000365_22002503.pdf | .pdf | 1067690 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000784_22-000367_22002523.pdf | .pdf | 752491 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000909_22-000395_22002826.pdf | .pdf | 757699 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000910_22-000397_22002836.pdf | .pdf | 757707 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000912_22-000400_22002852.pdf | .pdf | 758480 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000927_22-000413_22002927.pdf | .pdf | 684088 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000939_22-000416_22002975.pdf | .pdf | 801948 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22000983_22-000441_22003160.pdf | .pdf | 678724 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22001106_22-000452_22003347.pdf | .pdf | 536335 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22001107_22-000454_22003353.pdf | .pdf | 747479 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22001120_22-000457_22003394.pdf | .pdf | 2909163 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22001122_22-000460_22003415.pdf | .pdf | 694521 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22001123_22-000461_22003422.pdf | .pdf | 427411 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22001154_22-000466_22003456.pdf | .pdf | 694593 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22001187_22-000472_22003511.pdf | .pdf | 564897 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22001243_22-000493_22003709.pdf | .pdf | 611746 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22001254_22-000500_22003761.pdf | .pdf | 699709 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22001259_22-000498_22003745.pdf | .pdf | 5494944 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22001307_21-000496_21004475.pdf | .pdf | 581267 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22001315_22-000520_22003889.pdf | .pdf | 406583 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22001322_22-000522_22003919.pdf | .pdf | 306367 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22001331_22-000530_22003964.pdf | .pdf | 847812 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22001382_22-000532_22004056.pdf | .pdf | 623166 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22001383_22-000533_22004060.pdf | .pdf | 159969 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22001446_22-000535_22004121.pdf | .pdf | 243222 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22001447_23-000536_23004519.pdf | .pdf | 829157 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22001447_23-000537_23004547.pdf | .pdf | 829157 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22001447_23-000538_23004551.pdf | .pdf | 828927 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22001450_22-000540_22004125.pdf | .pdf | 581135 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22001531_22-000544_22004193.pdf | .pdf | 979661 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22001536_22-000547_22004218.pdf | .pdf | 356901 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22001537_22-000548_22004221.pdf | .pdf | 234168 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22001541_22-000550_22004235.pdf | .pdf | 528577 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22001583_22-000553_22004256.pdf | .pdf | 856316 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22001589_22-000555_22004263.pdf | .pdf | 298775 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22001598_22-000556_22004274.pdf | .pdf | 145346 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22001604_22-000560_22004288.pdf | .pdf | 808577 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22001609_22-000564_22004317.pdf | .pdf | 501455 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/22001633_22-000567_22004367.pdf | .pdf | 3016295 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23000078_23-000021_23000153.pdf | .pdf | 326481 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23000230_23-000043_23000366.pdf | .pdf | 1793334 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23000230_23-000044_23000379.pdf | .pdf | 1793313 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23000267_23-000052_23000490.pdf | .pdf | 313420 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23000350_23-000065_23000587.pdf | .pdf | 441637 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23000356_23-000067_23000601.pdf | .pdf | 458959 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23000423_23-000071_23000692.pdf | .pdf | 301346 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23000424_23-000073_23000702.pdf | .pdf | 571402 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23000426_23-000074_23000705.pdf | .pdf | 614681 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23000433_23-000081_23000734.pdf | .pdf | 601946 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23000440_23-000082_23000738.pdf | .pdf | 1475890 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23000509_23-000191_23001602.pdf | .pdf | 687751 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23000585_23-000197_23001651.pdf | .pdf | 3055975 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23000586_23-000198_23001655.pdf | .pdf | 353403 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23000591_23-000201_23001669.pdf | .pdf | 695144 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23000667_23-000232_23001882.pdf | .pdf | 801266 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23000706_23-000235_23001919.pdf | .pdf | 353403 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23000709_23-000238_23001937.pdf | .pdf | 454573 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23000710_23-000239_23001940.pdf | .pdf | 212680 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23000713_23-000241_23001966.pdf | .pdf | 625862 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23000749_23-000246_23002002.pdf | .pdf | 768105 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23000755_23-000258_23002055.pdf | .pdf | 426480 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23000756_23-000259_23002058.pdf | .pdf | 912699 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23000838_23-000290_23002350.pdf | .pdf | 438563 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23000839_23-000291_23002383.pdf | .pdf | 220417 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23000840_23-000293_23002346.pdf | .pdf | 415427 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23000854_23-000294_23002396.pdf | .pdf | 325480 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23000895_23-000298_23002443.pdf | .pdf | 700406 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23000925_23-000303_23002548.pdf | .pdf | 255325 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23000926_23-000304_23002508.pdf | .pdf | 695475 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23000933_23-000312_23002580.pdf | .pdf | 1386376 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23000956_23-000315_23002635.pdf | .pdf | 431612 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23000956_23-000316_23002639.pdf | .pdf | 431622 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23000956_23-000317_23002643.pdf | .pdf | 431922 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23000956_23-000318_23002650.pdf | .pdf | 431895 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23000956_23-000319_23002657.pdf | .pdf | 431733 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23000956_23-000320_23002664.pdf | .pdf | 431904 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001007_23-000322_23002706.pdf | .pdf | 306559 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001008_23-000323_23002708.pdf | .pdf | 603226 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001009_23-000324_23002712.pdf | .pdf | 768196 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001074_23-000328_23002765.pdf | .pdf | 845358 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001075_23-000329_23002769.pdf | .pdf | 845358 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001083_23-000332_23002782.pdf | .pdf | 940043 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001084_23-000333_23002789.pdf | .pdf | 426959 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001086_23-000330_23002797.pdf | .pdf | 320064 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001139_23-000337_23002844.pdf | .pdf | 683803 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001151_23-000344_23002877.pdf | .pdf | 155932 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001153_23-000346_23002889.pdf | .pdf | 106896 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001154_23-000347_23002892.pdf | .pdf | 306059 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001155_23-000348_23002895.pdf | .pdf | 662765 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001170_23-000349_23002923.pdf | .pdf | 222343 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001171_23-000350_23002926.pdf | .pdf | 1005821 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001214_23-000481_23003994.pdf | .pdf | 599536 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001215_23-000483_23004002.pdf | .pdf | 157780 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001216_23-000484_23004005.pdf | .pdf | 813909 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001216_23-000485_23004013.pdf | .pdf | 813907 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001222_23-000487_23004023.pdf | .pdf | 666064 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001310_23-000488_23004098.pdf | .pdf | 737294 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001313_23-000492_23004108.pdf | .pdf | 426521 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001316_23-000493_23004115.pdf | .pdf | 733480 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001317_23-000494_23004118.pdf | .pdf | 296514 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001317_23-000495_23004123.pdf | .pdf | 296514 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001318_23-000496_23004128.pdf | .pdf | 331394 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001319_23-000497_23004132.pdf | .pdf | 967059 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001362_23-000498_23004153.pdf | .pdf | 275109 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001399_23-000503_23004213.pdf | .pdf | 777423 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001417_23-000505_23004249.pdf | .pdf | 1211349 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001418_23-000506_23004252.pdf | .pdf | 228699 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001454_23-000512_23004312.pdf | .pdf | 421370 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001455_23-000513_23004316.pdf | .pdf | 341189 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001458_23-000514_23004327.pdf | .pdf | 298505 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001481_23-000520_23004351.pdf | .pdf | 431892 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001517_23-000524_23004426.pdf | .pdf | 756040 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001545_23-000527_23004456.pdf | .pdf | 265568 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001569_23-000535_23004516.pdf | .pdf | 584815 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001672_23-000550_23004695.pdf | .pdf | 1541350 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/23001876_23-000580_23005018.pdf | .pdf | 225642 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000048_24-000007_24000031.pdf | .pdf | 215990 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000114_24-000010_24000139.pdf | .pdf | 788872 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000115_24-000011_24000135.pdf | .pdf | 421396 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000137_24-000012_24000175.pdf | .pdf | 293565 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000139_24-000013_24000178.pdf | .pdf | 811545 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000153_24-000062_24000580.pdf | .pdf | 765575 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000159_24-000063_24000582.pdf | .pdf | 816314 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000210_24-000067_24000639.pdf | .pdf | 692023 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000212_24-000070_24000726.pdf | .pdf | 2488910 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000213_24-000072_24000732.pdf | .pdf | 1160669 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000214_24-000074_24000738.pdf | .pdf | 1621448 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000268_24-000093_24000768.pdf | .pdf | 320971 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000270_24-000097_24000803.pdf | .pdf | 281401 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000287_24-000099_24000812.pdf | .pdf | 552368 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000313_24-000102_24000850.pdf | .pdf | 600485 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000334_24-000103_24000868.pdf | .pdf | 211461 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000363_24-000110_24000925.pdf | .pdf | 330524 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000404_24-000129_24001019.pdf | .pdf | 499218 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000422_24-000131_24001046.pdf | .pdf | 218008 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000454_24-000133_24001080.pdf | .pdf | 576567 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000464_24-000134_24001084.pdf | .pdf | 695417 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000465_24-000135_24001090.pdf | .pdf | 1685633 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000499_24-000153_24001171.pdf | .pdf | 426794 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000505_24-000155_24001178.pdf | .pdf | 1658419 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000545_24-000166_24001205.pdf | .pdf | 506925 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000563_24-000176_24001225.pdf | .pdf | 879882 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000566_24-000194_24001263.pdf | .pdf | 389916 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000568_24-000206_24001277.pdf | .pdf | 552321 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000570_24-000209_24001283.pdf | .pdf | 326089 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000598_24-000217_24001309.pdf | .pdf | 582801 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000601_24-000223_24001341.pdf | .pdf | 1097698 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000615_24-000236_24001356.pdf | .pdf | 1809036 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000619_24-000239_24001363.pdf | .pdf | 384968 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000636_24-000260_24001396.pdf | .pdf | 888522 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000649_24-000277_24001459.pdf | .pdf | 975582 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000655_24-000281_24001477.pdf | .pdf | 906787 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000659_24-000290_24001480.pdf | .pdf | 850283 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000664_24-000296_24001499.pdf | .pdf | 823647 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000680_24-000311_24001541.pdf | .pdf | 927797 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000708_24-000326_24001622.pdf | .pdf | 3894232 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000727_24-000331_24001643.pdf | .pdf | 557531 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000731_24-000334_24001652.pdf | .pdf | 2827396 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000742_24-000337_24001655.pdf | .pdf | 560036 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000755_24-000340_24001671.pdf | .pdf | 417833 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000777_24-000358_24001704.pdf | .pdf | 823945 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000782_24-000364_24001715.pdf | .pdf | 1021504 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000784_24-000371_24001723.pdf | .pdf | 289353 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000814_24-000379_24001764.pdf | .pdf | 825495 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000815_24-000382_24001766.pdf | .pdf | 943551 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000823_24-000388_24001782.pdf | .pdf | 3497233 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000824_24-000394_24001781.pdf | .pdf | 925652 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000834_24-000399_24001806.pdf | .pdf | 445852 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000835_24-000402_24001807.pdf | .pdf | 637661 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000836_24-000408_24001809.pdf | .pdf | 663437 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000837_24-000411_24001814.pdf | .pdf | 766149 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000864_24-000439_24001869.pdf | .pdf | 719046 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000866_24-000454_24001878.pdf | .pdf | 836192 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000879_24-000457_24001907.pdf | .pdf | 988288 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000918_24-000467_24001935.pdf | .pdf | 863939 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000919_24-000473_24001939.pdf | .pdf | 1889073 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000920_24-000476_24001953.pdf | .pdf | 419497 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000922_24-000485_24001951.pdf | .pdf | 1187543 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000932_24-000501_24001982.pdf | .pdf | 1675808 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000933_24-000504_24001983.pdf | .pdf | 322742 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000943_24-000516_24002016.pdf | .pdf | 3615569 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000948_24-000522_24002020.pdf | .pdf | 765054 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000958_24-000538_24002123.pdf | .pdf | 387053 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000959_24-000532_24002042.pdf | .pdf | 778084 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000964_24-000541_24002124.pdf | .pdf | 260914 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000965_24-000565_24002122.pdf | .pdf | 766802 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000969_24-000567_24002090.pdf | .pdf | 812033 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24000976_24-000577_24002111.pdf | .pdf | 771181 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24001087_24-000658_24002283.pdf | .pdf | 3632999 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24001088_24-000661_24002286.pdf | .pdf | 304056 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24001151_24-000703_24002387.pdf | .pdf | 418807 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24001153_24-000706_24002392.pdf | .pdf | 811610 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24001154_24-000709_24002395.pdf | .pdf | 3190311 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24001155_24-000712_24002397.pdf | .pdf | 3190649 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24001200_24-000715_24002415.pdf | .pdf | 3085808 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24001201_24-000718_24002419.pdf | .pdf | 1099857 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24001202_24-000721_24002425.pdf | .pdf | 374171 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24001218_24-000739_24002454.pdf | .pdf | 855529 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24001220_24-000742_24002464.pdf | .pdf | 444430 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24001224_24-000754_24002491.pdf | .pdf | 792218 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24001225_24-000762_24002493.pdf | .pdf | 1091535 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24001248_24-000785_24002546.pdf | .pdf | 1109571 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24001259_24-000802_24002583.pdf | .pdf | 841032 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24001260_24-000804_24002588.pdf | .pdf | 1318580 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24001316_24-000817_24002645.pdf | .pdf | 802970 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24001322_24-000823_24002661.pdf | .pdf | 553948 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24001326_24-000826_24002668.pdf | .pdf | 838058 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24001334_24-000861_24002734.pdf | .pdf | 695264 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24001346_24-000887_24002770.pdf | .pdf | 802970 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24001348_24-000890_24002774.pdf | .pdf | 452901 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24001350_24-000893_24002781.pdf | .pdf | 3747302 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24001364_24-000907_24002807.pdf | .pdf | 907646 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24001366_24-000910_24002810.pdf | .pdf | 907707 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24001376_24-000916_24002828.pdf | .pdf | 664281 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24001383_24-000919_24002858.pdf | .pdf | 402784 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24001385_24-000934_24002872.pdf | .pdf | 415111 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24001386_24-000937_24002873.pdf | .pdf | 385152 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24001405_24-000940_24002899.pdf | .pdf | 722424 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24001406_24-000943_24002901.pdf | .pdf | 723438 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24001418_24-000949_24002934.pdf | .pdf | 402696 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24001422_24-000975_24002964.pdf | .pdf | 646684 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24001423_24-000978_24002966.pdf | .pdf | 1056991 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24001424_24-000984_24002968.pdf | .pdf | 547593 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24001425_24-000987_24002977.pdf | .pdf | 415873 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24001428_24-000996_24002983.pdf | .pdf | 563887 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24001474_24-001010_24003060.pdf | .pdf | 847467 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24001494_24-001012_24003071.pdf | .pdf | 419209 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24001495_24-001015_24003072.pdf | .pdf | 913011 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24001525_24-001037_24003155.pdf | .pdf | 448176 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24001526_24-001052_24003160.pdf | .pdf | 418853 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24001570_24-001081_24003199.pdf | .pdf | 778425 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24001652_24-001103_24003310.pdf | .pdf | 388256 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24001716_24-001121_24003394.pdf | .pdf | 3778819 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/24001767_24-001250_24003574.pdf | .pdf | 726691 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000055_25-000003_25000041.pdf | .pdf | 2009462 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000056_25-000006_25000053.pdf | .pdf | 943400 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000057_25-000015_25000059.pdf | .pdf | 504541 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000129_25-000048_25000167.pdf | .pdf | 2390650 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000147_25-000060_25000177.pdf | .pdf | 952366 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000148_25-000053_25000179.pdf | .pdf | 952382 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000149_25-000059_25000181.pdf | .pdf | 716372 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000167_25-000075_25000214.pdf | .pdf | 1995246 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000187_25-000093_25000250.pdf | .pdf | 413440 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000189_25-000096_25000251.pdf | .pdf | 889621 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000190_25-000102_25000260.pdf | .pdf | 547959 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000216_25-000108_25000303.pdf | .pdf | 791474 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000243_25-000119_25000350.pdf | .pdf | 549142 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000251_25-000137_25000406.pdf | .pdf | 419562 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000260_25-000140_25000423.pdf | .pdf | 320345 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000284_25-000161_25000459.pdf | .pdf | 1081824 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000285_25-000167_25000461.pdf | .pdf | 903222 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000300_25-000191_25000527.pdf | .pdf | 856061 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000320_25-000209_25000549.pdf | .pdf | 760084 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000351_25-000244_25000604.pdf | .pdf | 423579 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000368_25-000250_25000625.pdf | .pdf | 571094 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000370_25-000253_25000634.pdf | .pdf | 890060 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000379_25-000260_25000651.pdf | .pdf | 855967 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000407_25-000278_25000724.pdf | .pdf | 470995 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000438_25-000319_25000792.pdf | .pdf | 547586 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000445_25-000328_25000817.pdf | .pdf | 781318 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000473_25-000337_25000847.pdf | .pdf | 713039 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000494_25-000348_25000910.pdf | .pdf | 772713 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000496_25-000357_25000921.pdf | .pdf | 833177 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000497_25-000360_25000922.pdf | .pdf | 833078 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000503_25-000363_25000927.pdf | .pdf | 825056 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000506_25-000372_25000942.pdf | .pdf | 1111084 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000527_25-000386_25000979.pdf | .pdf | 3922584 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000528_25-000389_25000980.pdf | .pdf | 3832448 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000529_25-000392_25000985.pdf | .pdf | 903048 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000531_25-000401_25001002.pdf | .pdf | 863163 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000543_25-000407_25001015.pdf | .pdf | 1005782 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000550_25-000413_25001028.pdf | .pdf | 649617 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000552_25-000416_25001029.pdf | .pdf | 722173 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000555_25-000419_25001046.pdf | .pdf | 774670 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000578_25-000465_25001122.pdf | .pdf | 1022682 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000595_25-000471_25001144.pdf | .pdf | 1060193 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000607_25-000479_25001167.pdf | .pdf | 3068747 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000624_25-000493_25001232.pdf | .pdf | 905475 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000632_25-000505_25001253.pdf | .pdf | 413681 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000634_25-000508_25001266.pdf | .pdf | 419387 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000662_25-000530_25001317.pdf | .pdf | 366181 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000663_25-000533_25001318.pdf | .pdf | 365548 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000694_25-000536_25001348.pdf | .pdf | 660288 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000723_25-000560_25001403.pdf | .pdf | 653836 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000724_25-000563_25001404.pdf | .pdf | 910663 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000725_25-000565_25001406.pdf | .pdf | 363451 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000726_25-000569_25001412.pdf | .pdf | 676173 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000732_25-000572_25001429.pdf | .pdf | 1302850 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000733_25-000581_25001435.pdf | .pdf | 1302746 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000748_25-000619_25001526.pdf | .pdf | 705161 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000753_25-000630_25001543.pdf | .pdf | 959159 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000769_25-000647_25001625.pdf | .pdf | 889647 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000782_25-000648_25001631.pdf | .pdf | 768708 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000787_25-000651_25001640.pdf | .pdf | 419493 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000818_25-000671_25001723.pdf | .pdf | 4132112 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000819_25-000674_25001737.pdf | .pdf | 783442 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000894_25-000779_25001912.pdf | .pdf | 678550 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000895_25-000782_25001914.pdf | .pdf | 3909121 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000914_25-000796_25001981.pdf | .pdf | 868856 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000915_25-000800_25001983.pdf | .pdf | 2104278 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000922_25-000803_25001985.pdf | .pdf | 2825249 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25000960_25-000819_25002015.pdf | .pdf | 4033250 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25001001_25-000866_25002188.pdf | .pdf | 3811685 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25001073_25-000933_25002360.pdf | .pdf | 795034 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25001079_25-000942_25002370.pdf | .pdf | 1270661 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25001089_25-000949_25002393.pdf | .pdf | 1040404 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25001100_25-000960_25002421.pdf | .pdf | 747271 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25001107_25-000967_25002438.pdf | .pdf | 419616 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25001196_25-001099_25002832.pdf | .pdf | 667871 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25001200_25-001104_25002845.pdf | .pdf | 965523 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25001203_25-001113_25002857.pdf | .pdf | 852047 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25001210_25-001120_25002865.pdf | .pdf | 773983 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25001215_25-001123_25002877.pdf | .pdf | 893054 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25001216_25-001125_25002882.pdf | .pdf | 839642 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25001221_25-001131_25002904.pdf | .pdf | 966782 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25001530_25-001456_25003735.pdf | .pdf | 3568097 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25001538_25-001466_25003745.pdf | .pdf | 1779339 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25001765_25-001696_25004259.pdf | .pdf | 701331 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25001770_25-001747_25004322.pdf | .pdf | 802302 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/25001778_25-001753_25004334.pdf | .pdf | 1473103 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/26000021_26-000004_26000035.pdf | .pdf | 2243538 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/26000040_26-000006_26000052.pdf | .pdf | 408479 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/26000096_26-000067_26000176.pdf | .pdf | 7037197 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/26000097_26-000061_26000177.pdf | .pdf | 724427 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/26000143_26-000085_26000222.pdf | .pdf | 899987 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/26000169_26-000097_26000255.pdf | .pdf | 445644 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/26000170_26-000100_26000258.pdf | .pdf | 885853 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/26000176_26-000109_26000267.pdf | .pdf | 1162595 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/26000180_26-000121_26000304.pdf | .pdf | 1004009 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/26000188_26-000136_26000335.pdf | .pdf | 889242 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/26000229_26-000150_26000398.pdf | .pdf | 425726 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/26000231_26-000153_26000409.pdf | .pdf | 954495 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/26000253_26-000165_26000460.pdf | .pdf | 404877 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/26000290_26-000212_26000551.pdf | .pdf | 3169082 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/26000374_26-000303_26000784.pdf | .pdf | 449552 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/26000406_26-000310_26000820.pdf | .pdf | 4068037 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/26000450_26-000322_26000856.pdf | .pdf | 424570 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/26000467_26-000364_26000922.pdf | .pdf | 1024088 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/26000475_26-000370_26000927.pdf | .pdf | 3171315 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/26000498_26-000394_26001002.pdf | .pdf | 419350 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/26000627_26-000470_26001183.pdf | .pdf | 753956 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/26000645_26-000535_26001438.pdf | .pdf | 389703 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/26000646_26-000537_26001439.pdf | .pdf | 390873 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/26000665_26-000539_26001492.pdf | .pdf | 400325 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/26000675_26-000543_26001514.pdf | .pdf | 3136664 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/26000678_26-000551_26001525.pdf | .pdf | 821259 | ocl_order |
| 00_INPUT Documents/OCL/OCL G1 G2 21_22_23_24_25_26 PO_PROD. SHEET_ODP/26000746_26-000559_26001623.pdf | .pdf | 1018003 | ocl_order |
| 00_INPUT Documents/OCL/OCL Master/Example Order Check List G2.pdf | .pdf | 580906 | ocl_template |
| 00_INPUT Documents/OCL/OCL Master/VS 10 - Order Check  List.04 new.pdf | .pdf | 745212 | ocl_template |
| 00_INPUT Documents/OCL/OCL Master/VS 12 - Order Check  List.04 new.pdf | .pdf | 679726 | ocl_template |
| 00_INPUT Documents/OCL/OCL Master/VS 12 H  - Order Check List.02 new.pdf | .pdf | 626105 | ocl_template |
| 00_INPUT Documents/OCL/OCL Master/VS 15 H  - Order Check List.02 new.pdf | .pdf | 567578 | ocl_template |
| 00_INPUT Documents/OCL/OCL Master/VS 18 H  - Order Check List.02 new.pdf | .pdf | 581644 | ocl_template |
| 00_INPUT Documents/OCL/OCL Master/VS 3 - Order Check List.04 new.pdf | .pdf | 415312 | ocl_template |
| 00_INPUT Documents/OCL/OCL Master/VS 4 - Order Check List.04 new.pdf | .pdf | 632787 | ocl_template |
| 00_INPUT Documents/OCL/OCL Master/VS 6 - Order Check  List.04 new.pdf | .pdf | 633363 | ocl_template |
| 00_INPUT Documents/OCL/OCL Master/VS 8 - Order Check  List.04 new.pdf | .pdf | 702271 | ocl_template |
| 00_INPUT Documents/Variant Configurator G2.xlsm | .xlsm | 1186697 | g2_reference |
| 01_Prompt/PROMPT CONFIGURATOR Rev. 01 EN.docx | .docx | 33979 | specification |
| 01_Prompt/~$OMPT CONFIGURATOR Rev. 01 EN.docx | .docx | 162 | office_lock_file_skip |
| 02_Validation/Esempio VS06PES (0I14) - Scheda 640-26 - OdP 26001813.xlsx | .xlsx | 45285 | validation_reference |
| 02_Validation/scheda 551-26 VS04NES.pdf | .pdf | 821259 | validation_reference |
| 02_Validation/VS04NES_0023.xlsx | .xlsx | 37409 | validation_reference |
| 02_Validation/VS08PVD_0I03.xlsx | .xlsx | 2039023 | validation_reference |
| 21000091_21-000015_21000298.pdf | .pdf | 1429890 | ocl_order |
| 21000151_21-000038_21000388.pdf | .pdf | 868042 | ocl_order |
| 21000222_21-000061_21000644.pdf | .pdf | 1281978 | ocl_order |
| 21000308_21-000072_21000843.pdf | .pdf | 1099645 | ocl_order |
| 21000309_21-000075_21000868.pdf | .pdf | 893370 | ocl_order |
| 21000392_21-000155_21001159.pdf | .pdf | 2410374 | ocl_order |
| 21000490_21-000182_21001376.pdf | .pdf | 1359397 | ocl_order |
| 21000491_21-000183_21001382.pdf | .pdf | 1094112 | ocl_order |
| 21000546_21-000203_21001682.pdf | .pdf | 1259301 | ocl_order |
| 21000549_21-000209_21001721.pdf | .pdf | 1232213 | ocl_order |
| 21000869_21-000306_21002638.pdf | .pdf | 183494 | ocl_order |
| 21000919_21-000320_21002834.pdf | .pdf | 184868 | ocl_order |
| 21000971_21-000337_21002973.pdf | .pdf | 3371974 | ocl_order |
| 21001050_21-000370_21003219.pdf | .pdf | 1138982 | ocl_order |
| 21001053_21-000376_21003245.pdf | .pdf | 929421 | ocl_order |
| 21001187_21-000419_21003624.pdf | .pdf | 1874180 | ocl_order |
| 21001193_21-000426_21003678.pdf | .pdf | 1587739 | ocl_order |
| 21001200_21-000430_21003707.pdf | .pdf | 965564 | ocl_order |
| 21001246_21-000444_21003910.pdf | .pdf | 1273830 | ocl_order |
| 21001286_21-000453_21004013.pdf | .pdf | 1478038 | ocl_order |
| 21001294_21-000449_21004118.pdf | .pdf | 225302 | ocl_order |
| 21001373_21-000480_21004377.pdf | .pdf | 284227 | ocl_order |
| 21001393_21-000503_21004517.pdf | .pdf | 360427 | ocl_order |
| 21001394_21-000506_21004526.pdf | .pdf | 474259 | ocl_order |
| 21001397_21-000508_21004536.pdf | .pdf | 596924 | ocl_order |
| 21001443_21-000511_21004641.pdf | .pdf | 592418 | ocl_order |
| 21001449_21-000515_21004669.pdf | .pdf | 306101 | ocl_order |
| 21001505_21-000525_21004760.pdf | .pdf | 1214818 | ocl_order |
| 21001507_21-000528_21004794.pdf | .pdf | 284227 | ocl_order |
| 22000075_22-000022_22000186.pdf | .pdf | 428171 | ocl_order |
| 22000080_22-000012_22000117.pdf | .pdf | 729615 | ocl_order |
| 22000081_22-000013_22000135.pdf | .pdf | 641518 | ocl_order |
| 22000089_22-000023_22000213.pdf | .pdf | 323479 | ocl_order |
| 22000095_22-000029_22000252.pdf | .pdf | 636797 | ocl_order |
| 22000096_22-000030_22000262.pdf | .pdf | 634728 | ocl_order |
| 22000104_22-000031_22000278.pdf | .pdf | 1251481 | ocl_order |
| 22000170_22-000044_22000387.pdf | .pdf | 503296 | ocl_order |
| 22000227_22-000053_22000450.pdf | .pdf | 595610 | ocl_order |
| 22000267_22-000112_22000932.pdf | .pdf | 1175561 | ocl_order |
| 22000271_22-000117_22000957.pdf | .pdf | 595837 | ocl_order |
| 22000284_22-000118_22000988.pdf | .pdf | 1822677 | ocl_order |
| 22000333_22-000162_22001193.pdf | .pdf | 1484950 | ocl_order |
| 22000336_22-000165_22001229.pdf | .pdf | 162198 | ocl_order |
| 22000382_22-000174_22001287.pdf | .pdf | 427272 | ocl_order |
| 22000437_22-000177_22001414.pdf | .pdf | 447655 | ocl_order |
| 22000441_22-000178_22001409.pdf | .pdf | 563811 | ocl_order |
| 22000443_22-000180_22001402.pdf | .pdf | 499938 | ocl_order |
| 22000519_22-000225_22001587.pdf | .pdf | 693148 | ocl_order |
| 22000524_22-000226_22001600.pdf | .pdf | 3344818 | ocl_order |
| 22000580_22-000257_22001808.pdf | .pdf | 509130 | ocl_order |
| 22000584_22-000263_22001841.pdf | .pdf | 1926669 | ocl_order |
| 22000585_22-000266_22001865.pdf | .pdf | 1848476 | ocl_order |
| 22000589_22-000269_22001889.pdf | .pdf | 372705 | ocl_order |
| 22000592_22-000271_22001901.pdf | .pdf | 349528 | ocl_order |
| 22000593_22-000274_22001925.pdf | .pdf | 402469 | ocl_order |
| 22000625_22-000293_22002073.pdf | .pdf | 564341 | ocl_order |
| 22000664_22-000312_22002183.pdf | .pdf | 694781 | ocl_order |
| 22000665_22-000313_22002188.pdf | .pdf | 828336 | ocl_order |
| 22000672_22-000314_22002201.pdf | .pdf | 1078594 | ocl_order |
| 22000723_22-000344_22002410.pdf | .pdf | 880355 | ocl_order |
| convert_pdfs.py | .py | 2992 | auxiliary |
| G1.5 machine model.xlsx | .xlsx | 17497 | machine_mapping |
| Markdown/21000091_21-000015_21000298.md | .md | 8001 | markdown_fallback |
| Markdown/21000151_21-000038_21000388.md | .md | 8273 | markdown_fallback |
| Markdown/21000222_21-000061_21000644.md | .md | 9639 | markdown_fallback |
| Markdown/21000308_21-000072_21000843.md | .md | 8282 | markdown_fallback |
| Markdown/21000309_21-000075_21000868.md | .md | 7667 | markdown_fallback |
| Markdown/21000392_21-000155_21001159.md | .md | 7754 | markdown_fallback |
| Markdown/21000490_21-000182_21001376.md | .md | 7975 | markdown_fallback |
| Markdown/21000491_21-000183_21001382.md | .md | 8159 | markdown_fallback |
| Markdown/21000546_21-000203_21001682.md | .md | 8024 | markdown_fallback |
| Markdown/21000869_21-000306_21002638.md | .md | 8314 | markdown_fallback |
| Markdown/21000971_21-000337_21002973.md | .md | 8401 | markdown_fallback |
| Markdown/21001193_21-000426_21003678.md | .md | 8131 | markdown_fallback |
| Markdown/21001286_21-000453_21004013.md | .md | 8190 | markdown_fallback |
| Markdown/21001294_21-000449_21004118.md | .md | 8267 | markdown_fallback |
| Markdown/21001373_21-000480_21004377.md | .md | 7892 | markdown_fallback |
| Markdown/21001393_21-000503_21004517.md | .md | 7487 | markdown_fallback |
| Markdown/21001394_21-000506_21004526.md | .md | 7956 | markdown_fallback |
| Markdown/21001397_21-000508_21004536.md | .md | 8451 | markdown_fallback |
| Markdown/21001443_21-000511_21004641.md | .md | 8253 | markdown_fallback |
| Markdown/21001449_21-000515_21004669.md | .md | 8361 | markdown_fallback |
| Markdown/21001505_21-000525_21004760.md | .md | 8206 | markdown_fallback |
| Markdown/21001507_21-000528_21004794.md | .md | 7892 | markdown_fallback |
| Markdown/22000075_22-000022_22000186.md | .md | 5504 | markdown_fallback |
| Markdown/22000080_22-000012_22000117.md | .md | 8397 | markdown_fallback |
| Markdown/22000081_22-000013_22000135.md | .md | 8349 | markdown_fallback |
| Markdown/22000095_22-000029_22000252.md | .md | 7833 | markdown_fallback |
| Markdown/22000096_22-000030_22000262.md | .md | 7835 | markdown_fallback |
| Markdown/22000170_22-000044_22000387.md | .md | 7969 | markdown_fallback |
| Markdown/22000227_22-000053_22000450.md | .md | 8305 | markdown_fallback |
| Markdown/22000267_22-000112_22000932.md | .md | 7932 | markdown_fallback |
| Markdown/22000271_22-000117_22000957.md | .md | 5189 | markdown_fallback |
| Markdown/22000333_22-000162_22001193.md | .md | 8213 | markdown_fallback |
| Markdown/22000382_22-000174_22001287.md | .md | 5421 | markdown_fallback |
| Markdown/22000437_22-000177_22001414.md | .md | 5524 | markdown_fallback |
| Markdown/22000443_22-000180_22001402.md | .md | 5507 | markdown_fallback |
| Markdown/22000519_22-000225_22001587.md | .md | 9447 | markdown_fallback |
| Markdown/22000524_22-000226_22001600.md | .md | 7984 | markdown_fallback |
| Markdown/22000584_22-000263_22001841.md | .md | 8414 | markdown_fallback |
| Markdown/22000585_22-000266_22001865.md | .md | 8414 | markdown_fallback |
| Markdown/22000589_22-000269_22001889.md | .md | 8769 | markdown_fallback |
| Markdown/22000592_22-000271_22001901.md | .md | 8816 | markdown_fallback |
| Markdown/22000593_22-000274_22001925.md | .md | 8885 | markdown_fallback |
| Markdown/22000664_22-000312_22002183.md | .md | 9188 | markdown_fallback |
| Markdown/22000665_22-000313_22002188.md | .md | 5375 | markdown_fallback |
| Markdown/22000672_22-000314_22002201.md | .md | 8301 | markdown_fallback |
| Markdown/22000723_22-000344_22002410.md | .md | 9191 | markdown_fallback |
| Markdown/Pruefbericht.json | .json | 16251 | markdown_fallback |
| Markdown/Umwandlungsbericht.md | .md | 9089 | markdown_fallback |
| requirements.txt | .txt | 74 | auxiliary |
| run_pipeline.py | .py | 740 | auxiliary |

G2-Referenz: Spalte N ist die Auswahlspalte. Ihre Formeln werden nur dokumentiert, nicht als G1.5-Regeln übernommen.