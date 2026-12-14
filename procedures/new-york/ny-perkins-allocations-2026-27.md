---
schema_version: 1
corpus: states-career-technical-education
jurisdiction: new-york
id: ny-perkins-allocations-2026-27
title: 2026-2027 Perkins Allocations
doc_type: procedure
citation: NYSED, 2026-2027 Perkins Allocations
authority_level: ''
issuing_body: New York State Education Department, Office of Career and Technical Education
source_url: https://www.nysed.gov/sites/default/files/programs/career-technical-education/2026-2027-perkins-allocations.pdf
source_format: pdf
retrieved: '2026-12-05'
source_sha256: 878755848a0ebc72e5600efdb9a3262609650f7532572dae1919e84beb039ede
effective_date: null
source_version: ''
status: current
content_mode: verbatim
conversion_notes: 'Text extracted with pdftotext -layout (page headers, footers and column layout kept
  as extracted; form feeds and trailing spaces removed; ligature glyphs such as fi and fl written as their
  letters). The PDF''s text layer is wrong in 49 places, which are written here as the pages print them
  (nothing else is changed). Its two Calibri faces (SJETGO+Calibri on page 1, BHSQCW+Calibri-Bold on pages
  2 to 18) draw ligature glyphs that the text layer loses. 26 replacement characters (U+FFFD: glyph codes
  the font maps to no character) stand for the "ti" ligature in ''allocations'', ''legislation'', ''population'',
  ''Section'', ''definition'' (page 1) and in Scotia, Frontier, Institute, Utica, Huntington (twice),
  Monticello, Saugerties, Stillwater and Hastings, for "ft" in Afton and Clifton (twice), for "tf" in
  Westfield, Hartford (twice) and Wheatfield, and for "tti" in Attica and Mattituck. The "tt" ligature
  (glyph code 0x01A9 of both faces, which the font reads as a single ''t'') was drawn 23 times (page 1
  twice, pages 2 to 15 twenty-one times), so place names read one letter short (''Cataraugus'', ''Platsburgh'',
  ''Eten''); they are written Cattaraugus (three times), Rotterdam, Endicott, Ellicottville, Little (twice),
  Plattsburgh, Charlotte, Jewett, Pittsford, Henrietta, Levittown, Hewlett, Chittenango, Dewitt, Lafayette,
  Fayetteville, Wolcott, Brittonkill, Prattsburgh and Van Etten. Each of the 49 was proven from the PDF
  itself: the glyph code drawn at that place in the content stream; the glyph''s width against the plain
  letters it joins in the same face (the "tt" glyph 634 in the regular face against 335 for a plain t,
  656 in the bold against 347; "ti" 585 against 593 for t and i in the bold and 557 against 564 in the
  regular; "ft" 636, "tf" 633 and "tti" 895 against sums of 663, 663 and 940); the page rendered at 250
  dpi and read, which prints each name with the ligature drawn as one connected glyph; and, where the
  word is printed intact elsewhere in the PDF (Cattaraugus in capitals in two BOCES names; ''Allocations''
  in the page title, set in a face without ligatures), that print. No other place name has a second printing
  in the PDF, so for those the glyph evidence and the rendered page carry it. No other glyph of either
  face is one the text layer gets wrong. Every row (12-digit identifier, recipient, amount: 673 rows)
  was compared with a second reading of the same PDF (the word boxes of pdftotext -bbox) and agrees, and
  the rows of each of the 37 service areas add up to the printed ''SERVICE AREA TOTAL'' within the rounding
  of the printed dollars. The reader (src/states/new-york.py) restores the words by page and by count
  and refuses a PDF that differs. The table''s column alignment moves by a character or two where a word
  was lengthened.'
last_verified: ''
verified_by: ''
maintainer: ''
relationships:
  implements: []
  implemented_by: []
  references_external:
  - federal-reference:20-usc-2351
  related: []
  supersedes: []
tags:
- funding
- level-secondary
---

> **NON-AUTHORITATIVE.** This is a convenience copy for machine reading. The official text is published at the source URL above. Verify at source before relying on it.

# 2026-2027 Perkins Allocations (NYSED, 2026-2027 Perkins Allocations)

## At a glance

The Department's table of each recipient's 2026-27 secondary Perkins allocation, with the formula's source.

## Full text

                              2026-2027 Perkins Allocations
The allocations are determined by applying a formula defined in the legislation to U.S. Census
data that counts school-aged children at the district level. Since the formula is run using U.S.
Census data, changes in allocations reflect changes in population. See the Perkins Section 131 of
the Perkins legislation for federal definition of the formula.

   Capital Region BOCES                                 Oneida-Herkimer-Madison BOCES
   Broome-Delaware-Tioga BOCES                          Onondaga-Cortland-Madison BOCES
   Buffalo City CD                                       Wayne-Finger Lakes BOCES
   Cattaraugus-Allegany-Erie-Wyoming BOCES               Orange-Ulster BOCES
   Cayuga-Onondaga BOCES                                Orleans-Niagara BOCES
   Clinton-Essex-Warren-Washington BOCES                Oswego BOCES
   Delaware-Chenango-Madison-Otsego BOCES               Putnam-Northern Westchester BOCES
   Dutchess BOCES                                       Questar III BOCES
   Erie 1 BOCES                                         Rochester City SD
   Erie 2-Chautauqua-Cattaraugus BOCES                   Rockland BOCES
   Franklin-Essex-Hamilton BOCES                        St. Lawrence-Lewis BOCES
   Otsego Northern Catskills BOCES                      Greater Southern Tier BOCES
   Hamilton-Fulton-Montgomery BOCES                     Eastern Suffolk BOCES
   Herkimer-Fulton-Hamilton-Otsego BOCES                Western Suffolk BOCES
   Jefferson-Lewis-Hamilton-Herkimer-Oneida BOCES        Sullivan BOCES
   Genesee Valley BOCES                                 Syracuse City SD
   Madison-Oneida BOCES                                 Tompkins-Seneca-Tioga BOCES
   Monroe 1 BOCES                                       Ulster BOCES
   Monroe 2-Orleans BOCES                               Washington-Saratoga-Warren-Hamilton-Essex BOCES
   Nassau BOCES                                         Westchester BOCES
   New York City DOE                                    Yonkers City SD

 800000048663       NEW YORK CITY DOE                                                    $15,756,936

 800000052968       BUFFALO CITY SD                                                      $664,499

 800000050065       ROCHESTER CITY SD                                                    $537,623

 800000040902       SYRACUSE CITY SD                                                     $334,225

 800000034777       YONKERS CITY SD                                                      $282,204

 800000055273       CAPITAL REGION BOCES                                                 -
 800000055729       Albany City SD                                                       $150,989
 800000055478       Berne-Knox-Westerlo CSD                                              $5,701
 800000055452       Bethlehem CSD                                                        $19,922
 800000055435       Ravena-Coeymans-Selkirk CSD                                          $12,867
 800000055422       Cohoes City SD                                                       $23,450
 800000055401       South Colonie CSD                                                    $34,926
 800000061851       North Colonie CSD                                                    $36,033
 800000055319       Green Island UFSD                                                    $3,091
 800000055306       Guilderland CSD                                                      $26,921
 800000055278       Voorheesville CSD                                                    $5,529
 800000055260       Watervliet City SD                                                   $18,582

April 2026                                    Back to top                                            1

                          2026-2027 Perkins Allocations
 800000038704   Burnt Hills-Ballston Lake CSD             $15,213
 800000038684   Shenendehowa CSD                          $49,684
 800000038466   Duanesburg CSD                            $3,491
 800000038470   Scotia-Glenville CSD                       $16,006
 800000038458   Niskayuna CSD                             $21,178
 800000038414   Schalmont CSD                             $11,181
 800000038420   Rotterdam-Mohonasen CSD                    $22,050
 800000038389   Schenectady City SD                       $143,917
 800000038226   Middleburgh CSD                           $4,979
 800000038232   Cobleskill-Richmondville CSD              $14,769
 800000038200   Schoharie CSD                             $7,929
 800000038194   Sharon Springs CSD                        $3,057

                SERVICE AREA TOTAL                        $651,464

 800000054823   BROOME-DELAWARE-TIOGA BOCES               -
 800000055102   Chenango Forks CSD                        $10,221
 800000055103   Binghamton City SD                        $81,661
 800000054991   Harpursville CSD                          $7,711
 800000055000   Susquehanna Valley CSD                    $11,346
 800000054967   Chenango Valley CSD                       $12,245
 800000054962   Maine-Endwell CSD                         $17,032
 800000054954   Deposit CSD                               $5,577
 800000054925   Whitney Point CSD                         $12,674
 800000054912   Union-Endicott CSD                         $41,229
 800000054903   Johnson City CSD                          $31,120
 800000054880   Vestal CSD                                $25,156
 800000054848   Windsor CSD                               $11,636
 800000036531   Newark Valley CSD                         $10,347
 800000036523   Owego-Apalachin CSD                       $14,975
 800000036474   Tioga CSD                                 $6,727

                SERVICE AREA TOTAL                        $299,658

 800000054613   CATTARAUGUS-ALLEGANY-ERIE-WYOMING BOCES   -
 800000055223   Andover CSD                               $2,425
 800000055232   Genesee Valley CSD                        $5,919
 800000055215   Belfast CSD                               $4,604
 800000055179   Friendship CSD                            $4,130
 800000055167   Fillmore CSD                              $9,627
 800000055156   Whitesville CSD                           $2,480
 800000055145   Cuba-Rushford CSD                         $11,731
 800000055799   Scio CSD                                  $3,134
 800000055800   Wellsville CSD                            $11,821
 800000055126   Bolivar-Richburg CSD                      $7,197
 800000054835   West Valley CSD                           $2,495

April 2026                                Back to top                2

                         2026-2027 Perkins Allocations
 800000054808   Allegany-Limestone CSD                   $13,266
 800000054788   Ellicottville CSD                         $4,534
 800000054780   Franklinville CSD                        $11,940
 800000054770   Hinsdale CSD                             $6,774
 800000054755   Cattaraugus-Little Valley CSD              $16,202
 800000054734   Olean City SD                            $39,127
 800000054689   Portville CSD                            $7,243
 800000054668   Randolph CSD                             $15,466
 800000054637   Salamanca City SD                        $24,344
 800000054634   Yorkshire-Pioneer CSD                    $24,161

                SERVICE AREA TOTAL                       $228,620

 800000054454   CAYUGA-ONONDAGA BOCES                    -
 800000054614   Auburn City SD                           $48,143
 800000054541   Weedsport CSD                            $4,753
 800000054544   Cato-Meridian CSD                        $6,505
 800000054518   Southern Cayuga CSD                      $6,388
 800000054525   Port Byron CSD                           $7,653
 800000054473   Moravia CSD                              $7,788
 800000054503   Union Springs CSD                        $5,469
 800000041062   Jordan-Elbridge CSD                      $7,805
 800000040919   Skaneateles CSD                          $6,565

                SERVICE AREA TOTAL                       $101,070

 800000053767   CLINTON-ESSEX-WARREN-WASHINGTON BOCES    -
 800000053921   Ausable Valley CSD                       $10,543
 800000053899   Beekmantown CSD                          $17,023
 800000053886   Northeastern Clinton CSD                 $11,393
 800000053881   Chazy UFSD                               $3,043
 800000053866   Northern Adirondack CSD                  $8,145
 800000053872   Peru CSD                                 $15,834
 800000053831   Plattsburgh City SD                       $21,790
 800000053798   Saranac CSD                              $10,725
 800000051904   Crown Point CSD                          $2,186
 800000051883   Keene CSD                                $740
 800000051871   Moriah CSD                               $4,993
 800000051839   Schroon Lake CSD                         $1,884
 800000051823   Ticonderoga CSD                          $6,467
 800000051817   Willsboro CSD                            $2,021
 800000091298   Boquet Valley CSD                        $3,058

                SERVICE AREA TOTAL                       $119,846

April 2026                              Back to top                 3

                         2026-2027 Perkins Allocations
 800000053480   DELAWARE-CHENANGO-MADISON-OTSEGO BOCES   -
 800000054009   Afton CSD                                 $4,981
 800000054036   Bainbridge-Guilford CSD                  $6,987
 800000054027   Greene CSD                               $7,245
 800000054000   Unadilla Valley CSD                      $9,319
 800000053997   Norwich City SD                          $16,383
 800000053951   Otselic Valley CSD                       $3,073
 800000053958   Oxford Academy & CSD                     $6,113
 800000053941   Sherburne-Earlville CSD                  $10,030
 800000053588   Downsville CSD                           $1,260
 800000053586   Delaware Academy CSD at Delhi            $5,227
 800000053565   Franklin CSD                             $2,886
 800000053550   Hancock CSD                              $4,026
 800000053527   Sidney CSD                               $10,123
 800000053499   Walton CSD                               $8,310
 800000039903   Gilbertsville-Mount Upton CSD            $3,339
 800000039810   Otego-Unadilla CSD                       $5,755

                SERVICE AREA TOTAL                       $105,057

 800000053105   DUTCHESS BOCES                           -
 800000053483   Beacon City SD                           $17,746
 800000053450   Dover UFSD                               $10,309
 800000053443   Hyde Park CSD                            $24,528
 800000053413   Northeast CSD                            $5,361
 800000053390   Pawling CSD                              $6,180
 800000053377   Pine Plains CSD                          $5,934
 800000053351   Poughkeepsie City SD                     $51,820
 800000053261   Arlington CSD                            $43,996
 800000053252   Spackenkill UFSD                         $7,602
 800000053235   Red Hook CSD                             $9,174
 800000053216   Rhinebeck CSD                            $5,433
 800000053180   Wappingers CSD                           $60,436
 800000053121   Millbrook CSD                            $5,262

                SERVICE AREA TOTAL                       $253,780

 800000051926   ERIE 1 BOCES                             -
 800000053113   Alden CSD                                $9,113
 800000053090   Amherst CSD                              $24,484
 800000053047   Williamsville CSD                        $57,437
 800000052994   Sweet home CSD                           $34,438
 800000052339   Cheektowaga CSD                          $28,782
 800000052326   Cheektowaga-Maryvale UFSD                $21,361
 800000052312   Cleveland Hill UFSD                      $14,576
 800000052318   Depew UFSD                               $14,487

April 2026                             Back to top                  4

                        2026-2027 Perkins Allocations
 800000052297   Cheektowaga-Sloan UFSD                  $15,165
 800000052276   Clarence CSD                            $23,455
 800000052222   Grand Island CSD                        $16,459
 800000052195   Hamburg CSD                             $17,500
 800000052176   Frontier CSD                             $31,621
 800000052156   Lackawanna City SD                      $47,814
 800000052089   Lancaster CSD                           $31,465
 800000052061   Akron CSD                               $8,405
 800000052051   Tonawanda City SD                       $17,261
 800000051994   Kenmore-Tonawanda UFSD                  $63,081
 800000051957   West Seneca CSD                         $44,271

                SERVICE AREA TOTAL                      $521,176

 800000051900   ERIE 2-CHAUTAUQUA-CATTARAUGUS BOCES     -
 800000054679   Gowanda CSD                             $15,516
 800000054457   Southwestern CSD at Jamestown           $12,821
 800000054468   Frewsburg CSD                           $9,560
 800000054436   Cassadaga Valley CSD                    $11,495
 800000054415   Chautauqua Lake CSD                     $8,417
 800000054382   Pine Valley CSD (South Dayton)          $14,190
 800000054363   Clymer CSD                              $6,827
 800000054353   Dunkirk City SD                         $40,605
 800000054314   Bemus Point CSD                         $5,251
 800000054292   Falconer CSD                            $12,862
 800000054301   Silver Creek CSD                        $10,117
 800000054269   Forestville CSD                         $5,204
 800000054276   Panama CSD                              $7,261
 800000054265   Jamestown City SD                       $94,933
 800000054175   Fredonia CSD                            $17,237
 800000054155   Brocton CSD                             $6,323
 800000054166   Sherman CSD                             $7,606
 800000054139   Westfield CSD                            $7,108
 800000052988   East Aurora UFSD                        $9,307
 800000052287   Springville-Griffith Institute CSD         $10,941
 800000052269   Eden CSD                                $7,248
 800000052255   Iroquois CSD                            $10,969
 800000052251   Evans-Brant CSD (Lake Shore)            $15,280
 800000052163   Holland CSD                             $5,927
 800000052056   North Collins CSD                       $4,364
 800000052045   Orchard Park CSD                        $22,668

                SERVICE AREA TOTAL                      $380,036

April 2026                           Back to top                   5

                        2026-2027 Perkins Allocations
 800000051690   FRANKLIN-ESSEX-HAMILTON BOCES            -
 800000051868   Lake Placid CSD                          $4,722
 800000051805   Tupper Lake CSD                          $6,556
 800000051798   Chateaugay CSD                           $4,962
 800000051790   Salmon River CSD                         $19,342
 800000051779   Saranac Lake CSD                         $9,920
 800000051755   Malone CSD                               $24,927
 800000051709   Brushton-Moira CSD                       $10,208
 800000051699   St. Regis Falls CSD                      $2,896
 800000051412   Long Lake CSD                            $822

                SERVICE AREA TOTAL                       $84,355

 800000051427   OTSEGO-DELAWARE-SCHOHARIE-GREENE BOCES   -
 800000053602   Andes CSD                                $450
 800000053582   Charlotte Valley CSD                      $4,088
 800000053535   Margaretville CSD                        $2,630
 800000053510   Roxbury CSD                              $1,434
 800000053491   Stamford CSD                             $2,556
 800000053489   South Kortright CSD                      $2,529
 800000051460   Hunter-Tannersville CSD                  $4,464
 800000051437   Windham-Ashland-Jewett CSD                $3,675
 800000039891   Edmeston CSD                             $4,384
 800000039870   Laurens CSD                              $3,018
 800000039875   Schenevus CSD                            $1,795
 800000039861   Milford CSD                              $2,535
 800000039842   Morris CSD                               $3,363
 800000039848   Oneonta City SD                          $14,857
 800000033959   Cooperstown CSD                          $4,254
 800000039773   Cherry Valley-Springfield CSD             $4,501
 800000039779   Worcester CSD                            $2,630
 800000038272   Gilboa-Conesville CSD                    $2,416
 800000038241   Jefferson CSD                             $2,085

                SERVICE AREA TOTAL                       $67,665

 800000051402   HAMILTON-FULTON-MONTGOMERY BOCES         -
 800000051678   Gloversville City SD                     $37,858
 800000051668   Johnstown City SD                        $14,771
 800000051650   Mayfield CSD                              $7,372
 800000051634   Northville CSD                           $2,514
 800000051614   Broadalbin-Perth CSD                     $12,615
 800000051399   Wells CSD                                $566
 800000049983   Amsterdam City SD                        $54,379
 800000049948   Canajoharie CSD                          $13,602
 800000049922   Fonda-Fultonville CSD                    $11,492

April 2026                           Back to top                   6

                         2026-2027 Perkins Allocations
 800000049934   Fort Plain CSD                                   $15,826
 800000077474   Oppenheim-Ephratah-St. Johnsville CSD            $10,514

                SERVICE AREA TOTAL                               $181,509

 800000051259   HERKIMER-FULTON-HAMILTON-OTSEGO BOCES            -
 800000051407   West Canada Valley CSD                           $7,665
 800000051377   Frankfort-Schuyler CSD                           $8,235
 800000051334   Herkimer CSD                                     $14,351
 800000051319   Little Falls City SD                              $10,219
 800000051329   Dolgeville CSD                                   $7,836
 800000051324   Poland CSD                                       $4,147
 800000055802   Van Hornesville-Owen D. Young CSD                $3,870
 800000051281   Mount Markham CSD                                $10,191
 800000077473   Central Valley CSD at Ilion-Mohawk               $20,648
 800000039781   Richfield Springs CSD                             $4,858

                SERVICE AREA TOTAL                               $92,020

 800000051106   JEFFERSON-LEWIS-HAMILTON-HERKIMER-ONEIDA BOCES   -
 800000051293   Town Of Webb UFSD                                $1,184
 800000051252   South Jefferson CSD                               $15,397
 800000051247   Alexandria CSD                                   $4,138
 800000051235   Indian River CSD                                 $39,489
 800000051210   General Brown CSD                                $12,700
 800000051220   Thousand Islands CSD                             $7,724
 800000051198   Belleville-Henderson CSD                         $5,152
 800000051173   Sackets Harbor CSD                               $2,737
 800000051152   Lyme CSD                                         $3,110
 800000051158   La Fargeville CSD                                $5,681
 800000051181   Watertown City SD                                $58,611
 800000051113   Carthage CSD                                     $27,326
 800000051088   Copenhagen CSD                                   $4,397
 800000051095   Lowville Academy & CSD                           $14,817
 800000051063   South Lewis CSD                                  $10,328
 800000051059   Beaver River CSD                                 $7,841
 800000041461   Adirondack CSD                                   $13,071

                SERVICE AREA TOTAL                               $233,702

 800000033937   GENESEE VALLEY BOCES                             -
 800000034031   Alexander CSD                                    $5,976
 800000034034   Batavia City SD                                  $25,821
 800000034015   Byron-Bergen CSD                                 $6,814
 800000034019   Elba CSD                                         $2,713

April 2026                              Back to top                         7

                         2026-2027 Perkins Allocations
 800000033992   Le Roy CSD                               $8,884
 800000033993   Oakfield-Alabama CSD                      $5,499
 800000034000   Pavilion CSD                             $5,535
 800000034005   Pembroke CSD                             $6,594
 800000033916   Avon CSD                                 $6,059
 800000055770   Caledonia-Mumford CSD                    $5,239
 800000055774   Geneseo CSD                              $7,960
 800000033932   Livonia CSD                              $9,087
 800000033919   Mt. Morris CSD                           $6,429
 800000033924   Dansville CSD                            $12,778
 800000033930   Dalton-Nunda CSD (Keshequa)              $5,085
 800000033951   York CSD                                 $4,786
 800000050981   Wayland-Cohocton CSD                     $12,408
 800000050791   Attica CSD                                 $11,296
 800000050827   Letchworth CSD                           $7,981
 800000050805   Perry CSD                                $8,711
 800000050809   Warsaw CSD                               $6,841

                SERVICE AREA TOTAL                       $172,495

 800000050832   MADISON-ONEIDA BOCES                     -
 800000050945   Morrisville-Eaton CSD                    $4,963
 800000050941   Hamilton CSD                             $2,967
 800000050908   Canastota CSD                            $11,030
 800000050888   Madison CSD                              $6,136
 800000050877   Oneida City SD                           $15,608
 800000050864   Stockbridge Valley CSD                   $2,633
 800000041466   Camden CSD                               $21,372
 800000041368   Rome City SD                             $81,523
 800000041318   Sherrill City SD                         $16,717

                SERVICE AREA TOTAL                       $162,949

 800000050747   MONROE 1 BOCES                           -
 800000033987   Brighton CSD                             $19,682
 800000034083   East Irondequoit CSD                     $30,130
 800000034077   West Irondequoit CSD                     $25,702
 800000034100   Honeoye Falls-Lima CSD                   $10,635
 800000034104   Penfield CSD                              $25,153
 800000034511   Fairport CSD                             $32,493
 800000049999   East Rochester UFSD                      $9,611
 800000050008   Pittsford CSD                             $26,275
 800000050593   Rush-Henrietta CSD                        $46,901
 800000050660   Webster CSD                              $50,823

                SERVICE AREA TOTAL                       $277,405

April 2026                               Back to top                8

                          2026-2027 Perkins Allocations
 800000050749   MONROE 2-ORLEANS BOCES                    -
 800000034043   Gates Chili CSD                           $37,413
 800000051588   Greece CSD                                $103,453
 800000034093   Spencerport CSD                           $24,443
 800000034111   Hilton CSD                                $26,330
 800000050047   Churchville-Chili CSD                     $26,774
 800000050665   Brockport CSD                             $28,417
 800000050690   Wheatland-Chili CSD                       $5,520
 800000050758   Kendall CSD                               $5,645
 800000050761   Holley CSD                                $8,934

                SERVICE AREA TOTAL                        $266,931

 800000048694   NASSAU BOCES                              -
 800000049886   Glen Cove City SD                         $28,299
 800000049875   Hempstead UFSD                            $85,922
 800000049792   Uniondale UFSD                            $53,763
 800000049753   East Meadow UFSD                          $39,982
 800000049713   Levittown UFSD                             $33,391
 800000049690   Seaford UFSD                              $10,462
 800000049648   Roosevelt UFSD                            $30,118
 800000049608   Freeport UFSD                             $52,993
 800000049578   Baldwin UFSD                              $30,566
 800000049558   Oceanside UFSD                            $26,802
 800000049551   Malverne UFSD                             $12,331
 800000049523   Hewlett-Woodmere UFSD                      $26,199
 800000049493   Lawrence UFSD                             $57,982
 800000049449   Garden City UFSD                          $15,826
 800000049403   East Rockaway UFSD                        $6,492
 800000049385   Lynbrook UFSD                             $14,655
 800000049383   Rockville Centre UFSD                     $17,460
 800000049334   Wantagh UFSD                              $12,121
 800000049285   Island Trees UFSD                         $12,793
 800000049293   West Hempstead UFSD                       $18,017
 800000049260   Valley Stream Central HS District         $30,225
 800000049235   Sewanhaka Central HS District             $51,967
 800000049241   Bellmore-Merrick Central HS District      $24,678
 800000049221   Long Beach City SD                        $23,576
 800000049217   Westbury UFSD                             $33,958
 800000049157   East Williston UFSD                       $7,763
 800000049164   Roslyn UFSD                               $16,661
 800000049106   Port Washington UFSD                      $27,537
 800000049069   Manhasset UFSD                            $13,534
 800000049062   Great Neck UFSD                           $47,739
 800000049018   Herricks UFSD                             $18,266
 800000049007   Mineola UFSD                              $16,629
 800000048971   Carle Place UFSD                          $7,119

April 2026                               Back to top                 9

                         2026-2027 Perkins Allocations
 800000048966   North Shore CSD                          $12,245
 800000048948   Syosset CSD                              $31,552
 800000048920   Locust Valley CSD                        $13,182
 800000048891   Plainview-Old Bethpage CSD               $22,226
 800000048868   Oyster Bay-East Norwich CSD              $10,230
 800000048822   Jericho UFSD                             $17,124
 800000048806   Hicksville UFSD                          $37,593
 800000048780   Plainedge UFSD                           $12,329
 800000048758   Bethpage UFSD                            $14,489
 800000048748   Farmingdale UFSD                         $29,074
 800000048704   Massapequa UFSD                          $29,479

                SERVICE AREA TOTAL                       $1,135,349

 800000041151   ONEIDA-HERKIMER-MADISON BOCES            -
 800000050976   Brookfield CSD                            $1,994
 800000041438   Clinton CSD                              $8,588
 800000041427   New Hartford CSD                          $16,602
 800000041404   NY Mills UFSD                            $7,322
 800000041397   Sauquoit Valley CSD                      $8,474
 800000041401   Remsen CSD                               $3,807
 800000041312   Waterville CSD                           $7,962
 800000041293   Holland Patent CSD                       $14,979
 800000041284   Utica City SD                             $231,844
 800000041192   Westmoreland CSD                         $5,723
 800000041170   Oriskany CSD                             $5,040
 800000041147   Whitesboro CSD                           $26,818

                SERVICE AREA TOTAL                       $339,152

 800000040623   ONONDAGA-CORTLAND-MADISON BOCES          -
 800000053673   Cincinnatus CSD                          $4,914
 800000053659   Cortland City Sd                         $27,000
 800000053619   McGraw CSD                               $4,287
 800000053600   Homer CSD                                $12,900
 800000053590   Marathon CSD                             $8,772
 800000050963   Cazenovia CSD                            $7,678
 800000050957   DeRuyter CSD                             $3,458
 800000050848   Chittenango CSD                           $11,079
 800000041152   West Genesee CSD                         $27,704
 800000055803   North Syracuse CSD                       $60,466
 800000041101   East Syracuse Minoa CSD                  $22,622
 800000041078   Jamesville-Dewitt CSD                     $16,805
 800000041046   Fabius-Pompey CSD                        $4,096
 800000041013   Westhill CSD                             $11,223
 800000041022   Solvay UFSD                              $14,046

April 2026                              Back to top                 10

                         2026-2027 Perkins Allocations
 800000040996   Lafayette CSD                              $5,132
 800000041004   Baldwinsville CSD                         $33,366
 800000040971   Fayetteville-Manlius CSD                   $20,745
 800000040953   Marcellus CSD                             $8,174
 800000040932   Onondaga CSD                              $6,465
 800000040959   Liverpool CSD                             $53,194
 800000040643   Tully CSD                                 $4,833

                SERVICE AREA TOTAL                        $368,959

 800000040514   WAYNE-FINGER LAKES BOCES                  -
 800000040627   Canandaigua City SD                       $25,894
 800000033939   East Bloomfield CSD                        $5,955
 800000040585   Geneva City SD                            $22,860
 800000033927   Gorham-Middlesex CSD (Marcus Whitman)     $13,754
 800000033952   Manchester-Shortsville CSD (Red Jacket)   $5,991
 800000033956   Naples CSD                                $6,140
 800000040538   Phelps-Clifton Springs CSD                 $11,502
 800000033947   Honeoye CSD                               $4,254
 800000040525   Victor CSD                                $23,952
 800000038147   Romulus CSD                               $6,262
 800000038095   Seneca Falls CSD                          $11,672
 800000038087   Waterloo CSD                              $17,437
 800000035876   Newark CSD                                $21,283
 800000035863   Clyde-Savannah CSD                        $9,858
 800000035861   Lyons CSD                                 $13,271
 800000035828   Marion CSD                                $6,568
 800000035816   Wayne CSD                                 $15,811
 800000035823   Palmyra-Macedon CSD                       $15,070
 800000035797   Gananda CSD                               $5,762
 800000035784   Sodus CSD                                 $10,441
 800000034125   Williamson CSD                            $8,226
 800000035746   North Rose-Wolcott CSD                     $11,735
 800000035761   Red Creek CSD                             $6,773
 800000034473   Penn Yan CSD                              $22,198
 800000034448   Dundee CSD                                $13,363

                SERVICE AREA TOTAL                        $316,033

 800000040130   ORANGE-ULSTER BOCES                       -
 800000040518   Washingtonville CSD                       $43,870
 800000040500   Chester UFSD                              $6,518
 800000040474   Cornwall CSD                              $15,270
 800000040463   Pine Bush CSD                             $55,410
 800000040440   Goshen CSD                                $17,286
 800000033963   Highland Falls CSD                        $10,542

April 2026                                Back to top                11

                         2026-2027 Perkins Allocations
 800000040414   Middletown City SD                       $68,373
 800000040344   Minisink Valley CSD                      $23,170
 800000040341   Monroe-Woodbury CSD                      $67,427
 800000040264   Valley CSD (Montgomery)                  $28,718
 800000040250   Newburgh City SD                         $111,323
 800000040191   Port Jervis City SD                      $27,948
 800000040171   Tuxedo UFSD                              $1,374
 800000040158   Warwick Valley CSD                       $19,602
 800000040145   Florida UFSD                             $5,154
 800000036180   Marlboro CSD                             $12,237

                SERVICE AREA TOTAL                       $514,220

 800000050755   ORLEANS-NIAGARA BOCES                    -
 800000041739   Lewiston-Porter CSD                      $13,645
 800000041703   Lockport City SD                         $53,569
 800000041670   Newfane CSD                              $10,560
 800000041641   Niagara-Wheatfield CSD                    $29,363
 800000041624   Niagara Falls City SD                    $116,759
 800000041540   North Tonawanda City SD                  $35,466
 800000041504   Starpoint CSD                            $17,188
 800000041485   Royalton-Hartland CSD                    $10,156
 800000041492   Barker CSD                               $5,679
 800000041472   Wilson CSD                               $8,104
 800000050704   Albion CSD                               $17,853
 800000050771   Medina CSD                               $13,836
 800000050779   Lyndonville CSD                          $5,978

                SERVICE AREA TOTAL                       $338,157

 800000039913   OSWEGO BOCES                             -
 800000055804   Altmar-Parish-Williamstown CSD           $14,045
 800000040062   Fulton City SD                           $41,318
 800000040037   Hannibal CSD                             $16,802
 800000040024   Central Square CSD                       $35,472
 800000040003   Mexico CSD                               $22,536
 800000039981   Oswego City SD                           $50,525
 800000039935   Pulaski CSD                              $10,591
 800000039914   Sandy Creek CSD                          $8,286
 800000039925   Phoenix CSD                              $18,714

                SERVICE AREA TOTAL                       $218,290

April 2026                                Back to top               12

                         2026-2027 Perkins Allocations
 800000039673   PUTNAM-NORTHERN WESTCHESTER BOCES        -
 800000039764   Mahopac CSD                              $20,475
 800000039758   Carmel CSD                               $22,219
 800000039703   Haldane CSD                              $3,962
 800000039712   Putnam Valley CSD                        $8,926
 800000039691   Brewster CSD                             $20,097
 800000035724   Katonah-Lewisboro UFSD                   $12,776
 800000035721   Bedford CSD                              $28,196
 800000035699   Croton-Harmon UFSD                       $7,212
 800000035670   Hendrick Hudson CSD                      $12,426
 800000035177   Chappaqua CSD                            $13,096
 800000035087   North Salem CSD                          $4,792
 800000035059   Ossining UFSD                            $35,387
 800000035030   Briarcliff Manor UFSD                     $4,750
 800000035012   Peekskill City SD                        $28,547
 800000034906   Somers CSD                               $12,234
 800000034590   Lakeland CSD                             $26,249
 800000034575   Yorktown CSD                             $16,751

                SERVICE AREA TOTAL                       $278,094

 800000039363   QUESTAR III BOCES                        -
 800000053780   Taconic Hills CSD                        $12,347
 800000053763   Germantown CSD                           $3,652
 800000053737   Chatham CSD                              $8,113
 800000053704   Hudson City SD                           $18,096
 800000053697   Kinderhook CSD                           $10,497
 800000053693   New Lebanon CSD                          $3,743
 800000051526   Cairo-Durham CSD                         $9,513
 800000051508   Catskill CSD                             $14,309
 800000051490   Coxsackie-Athens CSD                     $9,978
 800000051466   Greenville CSD                           $8,367
 800000039658   Berlin CSD                               $6,278
 800000039638   Brunswick CSD (Brittonkill)               $7,218
 800000039628   East Greenbush CSD                       $26,774
 800000039588   Hoosick Falls CSD                        $11,081
 800000039593   Lansingburgh CSD                         $31,752
 800000039570   Rensselaer City SD                       $13,357
 800000039531   Averill Park CSD                         $14,693
 800000039496   Hoosic Valley CSD                        $6,578
 800000039488   Schodack CSD                             $5,995
 800000033960   Troy City SD                             $63,050

                SERVICE AREA TOTAL                       $285,391

April 2026                               Back to top                13

                         2026-2027 Perkins Allocations
 800000034138   ROCKLAND BOCES                                -
 800000039375   Clarkstown CSD                                $44,565
 800000039308   Nanuet UFSD                                   $14,437
 800000039267   Haverstraw-Stony Point CSD (North Rockland)   $74,289
 800000039239   South Orangetown CSD                          $15,092
 800000039227   Nyack UFSD                                    $20,922
 800000039153   Pearl River UFSD                              $12,672
 800000039150   Suffern CSD                                    $54,118
 800000039112   East Ramapo CSD (Spring Valley)               $694,810

                SERVICE AREA TOTAL                            $930,906

 800000038723   ST. LAWRENCE-LEWIS BOCES                      -
 800000051104   Harrisville CSD                               $2,685
 800000038923   Brasher Falls CSD                             $10,558
 800000038898   Canton CSD                                    $9,016
 800000038857   Clifton-Fine CSD                               $2,342
 800000038885   Colton-Pierrepont CSD                         $2,441
 800000038872   Gouverneur CSD                                $15,450
 800000038849   Hammond CSD                                   $3,189
 800000038832   Hermon-Dekalb CSD                             $5,451
 800000038823   Lisbon CSD                                    $4,599
 800000038825   Madrid-Waddington CSD                         $5,886
 800000038800   Massena CSD                                   $29,591
 800000038794   Morristown CSD                                $4,116
 800000038770   Norwood-Norfolk CSD                           $10,285
 800000038783   Ogdensburg City SD                            $15,883
 800000038780   Heuvelton CSD                                 $7,461
 800000038735   Parishville-Hopkinton CSD                     $4,745
 800000038714   Potsdam CSD                                   $10,618
 800000038695   Edwards-Knox CSD                              $5,528

                SERVICE AREA TOTAL                            $149,844

 800000038154   GREATER SOUTHERN TIER BOCES                   -
 800000055275   Alfred-Almond CSD                             $4,813
 800000055188   Canaseraga CSD                                $2,666
 800000054148   Elmira City SD                                $84,395
 800000054075   Horseheads CSD                                $28,516
 800000054045   Elmira Heights CSD                            $10,392
 800000038178   Odessa-Montour CSD                            $7,002
 800000038175   Watkins Glen CSD                              $9,549
 800000038068   Addison CSD                                   $15,747
 800000038051   Avoca CSD                                     $5,531
 800000038044   Bath CSD                                      $16,106
 800000037996   Bradford CSD                                  $3,730

April 2026                              Back to top                      14

                        2026-2027 Perkins Allocations
 800000037986   Campbell-Savona CSD                     $7,778
 800000037984   Corning City SD                         $45,015
 800000057900   Canisteo-Greenwood CSD                  $9,093
 800000037932   Hornell City SD                         $20,718
 800000037906   Arkport CSD                             $3,770
 800000037917   Prattsburgh CSD                          $5,601
 800000037908   Jasper-Troupsburg CSD                   $12,353
 800000037892   Hammondsport CSD                        $4,461
 800000036553   Waverly CSD                             $13,307
 800000036505   Spencer-Van Etten CSD                    $9,371

                SERVICE AREA TOTAL                      $319,915

 800000055835   EASTERN SUFFOLK BOCES                   -
 800000037732   Three Village CSD                       $26,467
 800000037708   Brookhaven-Comsewogue UFSD              $20,020
 800000037678   Sachem CSD                              $61,799
 800000037638   Port Jefferson UFSD                      $4,672
 800000037627   Mt. Sinai UFSD                          $9,032
 800000037613   Miller Place UFSD                       $11,168
 800000037612   Rocky Point UFSD                        $14,363
 800000037601   Middle Country CSD                      $55,181
 800000037570   Longwood CSD                            $58,373
 800000037538   Patchogue-Medford UFSD                  $44,178
 800000037483   William Floyd UFSD                      $72,592
 800000037468   Center Moriches UFSD                    $6,858
 800000037464   South Country CSD                       $32,012
 800000037445   East Hampton UFSD                       $8,779
 800000037420   Sag Harbor UFSD                         $5,840
 800000037240   Bay Shore UFSD                          $39,881
 800000037206   Islip UFSD                              $16,714
 800000037174   East Islip UFSD                         $18,338
 800000037171   Sayville UFSD                           $11,456
 800000037145   Bayport-Blue Point UFSD                 $9,280
 800000037153   Hauppauge UFSD                          $16,682
 800000037121   Connetquot CSD                          $27,488
 800000037081   West Islip UFSD                         $18,781
 800000037066   Brentwood UFSD                          $133,511
 800000037005   Central Islip UFSD                      $55,218
 800000036975   Shoreham-Wading River CSD               $8,693
 800000036960   Riverhead CSD                           $47,251
 800000036928   Shelter Island UFSD                     $1,270
 800000036831   Westhampton Beach UFSD                  $5,478
 800000036818   Hampton Bays UFSD                       $14,465
 800000036824   Southampton UFSD                        $9,899
 800000036802   Bridgehampton UFSD                      $1,481
 800000057901   Eastport-South Manor CSD                $14,725

April 2026                               Back to top               15

                         2026-2027 Perkins Allocations
 800000036790   Fishers Island UFSD                      $226
 800000036793   Southold UFSD                            $3,784
 800000036777   Greenport UFSD                           $5,409
 800000036747   Mattituck-Cutchogue UFSD                   $5,990

                SERVICE AREA TOTAL                       $897,356

 800000036719   WESTERN SUFFOLK BOCES                    -
 800000037849   Babylon UFSD                             $7,906
 800000037851   West Babylon UFSD                        $22,152
 800000037838   North Babylon UFSD                       $28,595
 800000037812   Lindenhurst UFSD                         $36,643
 800000037792   Copiague UFSD                            $37,897
 800000037782   Amityville UFSD                          $27,321
 800000037768   Deer Park UFSD                           $25,900
 800000037741   Wyandanch UFSD                           $24,210
 800000037399   Elwood UFSD                              $10,769
 800000037394   Cold Spring Harbor CSD                   $7,197
 800000037378   Huntington UFSD                           $33,687
 800000037376   Northport-East Northport UFSD            $22,625
 800000037344   Half Hollow Hills CSD                    $38,768
 800000037304   Harborfields CSD                          $13,078
 800000037281   Commack UFSD                             $26,221
 800000037260   South Huntington UFSD                     $38,988
 800000036899   Smithtown CSD                            $37,132
 800000036858   Kings Park CSD                           $14,194

                SERVICE AREA TOTAL                       $453,282

 800000036552   SULLIVAN BOCES                           -
 800000036680   Fallsburg CSD                            $35,247
 800000036664   Eldred CSD                               $6,014
 800000036656   Liberty CSD                              $27,475
 800000036631   Tri-Valley CSD                           $8,491
 800000093682   Rockland CSD                             $6,134
 800000036596   Monticello CSD                            $62,679
 800000036571   Sullivan West CSD                        $10,537

                SERVICE AREA TOTAL                       $156,578

 800000036339   TOMPKINS-SENECA-TIOGA BOCES              -
 800000038137   South Seneca CSD                         $12,724
 800000036545   Candor CSD                               $5,496
 800000036484   Dryden CSD                               $14,998
 800000036441   Groton CSD                               $8,372

April 2026                             Back to top                  16

                         2026-2027 Perkins Allocations
 800000036448   Ithaca City SD                                    $41,573
 800000036346   Lansing CSD                                       $7,806
 800000036356   Newfield CSD                                       $8,197
 800000036331   Trumansburg CSD                                   $7,988

                SERVICE AREA TOTAL                                $107,153

 800000036051   ULSTER BOCES                                      -
 800000036308   Kingston City SD                                  $56,523
 800000036218   Highland CSD                                      $10,751
 800000036197   Rondout Valley CSD                                $14,923
 800000036174   New Paltz CSD                                     $13,611
 800000036146   Onteora CSD                                       $11,496
 800000036121   Saugerties CSD                                     $20,057
 800000036105   Wallkill CSD                                      $19,929
 800000036084   Ellenville CSD                                    $19,209

                SERVICE AREA TOTAL                                $166,497

 800000035871   WASHINGTON-SARATOGA-WARREN-HAMILTON-ESSEX BOCES   -
 800000051887   Minerva CSD                                       $596
 800000051865   Newcomb CSD                                       $251
 800000051416   Indian Lake CSD                                   $985
 800000038652   Corinth CSD                                       $8,630
 800000038628   Galway CSD                                        $6,185
 800000038611   Mechanicville City SD                             $11,232
 800000038604   Ballston Spa CSD                                  $26,306
 800000038566   South Glens Falls CSD                             $19,889
 800000038575   Schuylerville CSD                                 $9,760
 800000038555   Saratoga Springs City SD                          $37,279
 800000038511   Stillwater CSD                                     $5,977
 800000038501   Waterford-Halfmoon UFSD                           $6,388
 800000036054   Bolton CSD                                        $1,220
 800000036058   North Warren CSD                                  $3,881
 800000036042   Glens Falls City SD                               $17,148
 800000036046   Johnsburg CSD                                     $2,354
 800000036013   Lake George CSD                                   $4,725
 800000035996   Hadley-Luzerne CSD                                $6,910
 800000036006   Queensbury UFSD                                   $23,606
 800000036007   Warrensburg CSD                                   $7,479
 800000035970   Argyle CSD                                        $4,269
 800000035958   Fort Ann CSD                                      $3,410
 800000035964   Fort Edward UFSD                                  $4,222
 800000035966   Granville CSD                                     $9,888
 800000035946   Greenwich CSD                                     $6,160
 800000035936   Hartford CSD                                       $3,828

April 2026                           Back to top                             17

                          2026-2027 Perkins Allocations
 800000035920   Hudson Falls CSD                          $20,917
 800000035907   Salem CSD                                 $5,394
 800000035895   Cambridge CSD                             $6,608
 800000035885   Whitehall CSD                             $7,916

                SERVICE AREA TOTAL                        $273,412

 800000034561   WESTCHESTER BOCES                         -
 800000035654   Eastchester UFSD                          $13,139
 800000035649   Tuckahoe UFSD                             $5,152
 800000035636   Bronxville UFSD                           $5,616
 800000035640   UFSD-Tarrytowns                           $18,353
 800000035624   Irvington UFSD                            $7,170
 800000035594   Dobbs Ferry UFSD                          $7,561
 800000035553   Hastings-On-Hudson UFSD                    $7,227
 800000035528   Ardsley UFSD                              $9,376
 800000035503   Edgemont UFSD                             $6,953
 800000035507   Greenburgh CSD                            $14,421
 800000035494   Elmsford UFSD                             $8,447
 800000035425   Harrison CSD                              $22,763
 800000035433   Mamaroneck UFSD                           $27,779
 800000035375   Mt. Pleasant CSD                          $10,060
 800000035358   Valhalla UFSD                             $6,920
 800000035300   Pleasantville UFSD                        $6,462
 800000035289   Mt. Vernon School District                $92,502
 800000035159   New Rochelle City SD                      $82,680
 800000035082   Byram Hills CSD                           $9,657
 800000034999   Pelham UFSD                               $11,741
 800000035005   Rye City SD                               $12,318
 800000034983   Rye Neck UFSD                             $7,563
 800000034957   Port Chester-Rye UFSD                     $44,857
 800000034947   Blind Brook-Rye UFSD                      $4,967
 800000034921   Scarsdale UFSD                            $16,478
 800000034913   White Plains City SD                      $51,994

                SERVICE AREA TOTAL                        $512,157

April 2026                               Back to top                 18

## Curator notes

Text extracted with pdftotext -layout (page headers, footers and column layout kept as extracted; form feeds and trailing spaces removed; ligature glyphs such as fi and fl written as their letters). The PDF's text layer is wrong in 49 places, which are written here as the pages print them (nothing else is changed). Its two Calibri faces (SJETGO+Calibri on page 1, BHSQCW+Calibri-Bold on pages 2 to 18) draw ligature glyphs that the text layer loses. 26 replacement characters (U+FFFD: glyph codes the font maps to no character) stand for the "ti" ligature in 'allocations', 'legislation', 'population', 'Section', 'definition' (page 1) and in Scotia, Frontier, Institute, Utica, Huntington (twice), Monticello, Saugerties, Stillwater and Hastings, for "ft" in Afton and Clifton (twice), for "tf" in Westfield, Hartford (twice) and Wheatfield, and for "tti" in Attica and Mattituck. The "tt" ligature (glyph code 0x01A9 of both faces, which the font reads as a single 't') was drawn 23 times (page 1 twice, pages 2 to 15 twenty-one times), so place names read one letter short ('Cataraugus', 'Platsburgh', 'Eten'); they are written Cattaraugus (three times), Rotterdam, Endicott, Ellicottville, Little (twice), Plattsburgh, Charlotte, Jewett, Pittsford, Henrietta, Levittown, Hewlett, Chittenango, Dewitt, Lafayette, Fayetteville, Wolcott, Brittonkill, Prattsburgh and Van Etten. Each of the 49 was proven from the PDF itself: the glyph code drawn at that place in the content stream; the glyph's width against the plain letters it joins in the same face (the "tt" glyph 634 in the regular face against 335 for a plain t, 656 in the bold against 347; "ti" 585 against 593 for t and i in the bold and 557 against 564 in the regular; "ft" 636, "tf" 633 and "tti" 895 against sums of 663, 663 and 940); the page rendered at 250 dpi and read, which prints each name with the ligature drawn as one connected glyph; and, where the word is printed intact elsewhere in the PDF (Cattaraugus in capitals in two BOCES names; 'Allocations' in the page title, set in a face without ligatures), that print. No other place name has a second printing in the PDF, so for those the glyph evidence and the rendered page carry it. No other glyph of either face is one the text layer gets wrong. Every row (12-digit identifier, recipient, amount: 673 rows) was compared with a second reading of the same PDF (the word boxes of pdftotext -bbox) and agrees, and the rows of each of the 37 service areas add up to the printed 'SERVICE AREA TOTAL' within the rounding of the printed dollars. The reader (src/states/new-york.py) restores the words by page and by count and refuses a PDF that differs. The table's column alignment moves by a character or two where a word was lengthened.
