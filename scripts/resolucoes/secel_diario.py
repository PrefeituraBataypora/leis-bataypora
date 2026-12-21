"""Resoluções da Educação (SECEL) transcritas do Diário Oficial dos Municípios (Assomasul).

Cada resolução vai para docs/resolucoes-secel/AAAA/resolucao-secel-NNN-AAAA.md, como as portarias: o texto vem do recorte
do Diário (do título até "Matéria enviada por"), com o aviso de que não substitui o publicado. Depois refaz o índice
da seção e o bloco do menu. A Resolução nº 009/2026 veio do PDF da página da prefeitura e não é refeita aqui.

Número repetido para outro ato (001/2026 de 27/02 e 005/2026 de 17/06): fica só o primeiro, como nas portarias,
até o Diário corrigir.

Uso: python3 scripts/resolucoes/secel_diario.py
"""
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "scripts/portarias"))
sys.path.insert(0, str(RAIZ / "scripts/diario"))
import extrair  # noqa: E402
import indice  # noqa: E402
import montar  # noqa: E402

DOCS = RAIZ / "docs"
# a seção do site; scripts/resolucoes/conselhos.py troca SECAO e SEC para montar as resoluções dos conselhos
SECAO = {"dir": "resolucoes-secel", "prefixo": "resolucao-secel", "nome": "Resolução SECEL",
         "orgao": "Secretaria Municipal de Educação, Cultura, Esporte e Lazer",
         "titulo": "Resoluções da Educação (SECEL)",
         "intro": "Resoluções da Secretaria Municipal de Educação, Cultura, Esporte e Lazer (SECEL) de Batayporã"}
SEC = DOCS / SECAO["dir"]
TEXTO = Path.home() / "Documents/leis-bataypora-fontes/diario"
AVISO = "Este texto não substitui o publicado no Diário Oficial da Assomasul."

# médias dos arts. 103 e 111 do regime escolar (003/2022, 009/2022, 002/2024 e 009/2025): no Diário são frações, e a
# extração perde a linha do divisor
FORMULAS = [("1° MB + 2° MB + 3° MB + 4° MB ≥ 6,0", "(1° MB + 2° MB + 3° MB + 4° MB) ÷ 4 ≥ 6,0"),
            ("MF = MA x 3 + EF x 2 ≥5,0", "MF = (MA x 3 + EF x 2) ÷ 5 ≥5,0")]
# capítulos da Educação Especial (006/2022 e 011/2025): o título em duas linhas
CAPITULOS_AEE = [
    ("CAPÍTULO III DO ATENDIMENTO EDUCACIONAL ESPECIALIZADO -\n\n**DA SALA DE RECURSO MULTIFUNCIONAL**",
     "**CAPÍTULO III**  \n**DO ATENDIMENTO EDUCACIONAL ESPECIALIZADO – DA SALA DE RECURSO "
     "MULTIFUNCIONAL**"),
    ("CAPÍTULO IV DO ATENDIMENTO EDUCACIONAL ESPECIALIZADO -\n\n**DA SALA DE APOIO PEDAGÓGICO "
     "INTERDISCIPLINAR**", "**CAPÍTULO IV**  \n**DO ATENDIMENTO EDUCACIONAL ESPECIALIZADO – DA SALA "
     "DE APOIO PEDAGÓGICO INTERDISCIPLINAR**"),
    ("CAPÍTULO V DO NÚCLEO DE ATENDIMENTO EDUCACIONAL ESPECIALIZADO MUNICIPAL-NAEEM\n",
     "**CAPÍTULO V**  \n**DO NÚCLEO DE ATENDIMENTO EDUCACIONAL ESPECIALIZADO MUNICIPAL-NAEEM**\n"
     "{ .centro }\n"),
    ("Assistente Social.  \nDISPOSIÇÕES GERAIS\n",
     "Assistente Social.\n\n**DISPOSIÇÕES GERAIS**\n{ .centro }\n")]
# listas com letras que a extração junta numa linha só, nas resoluções 003/2022 e 009/2022
REGIME_2022 = FORMULAS + [("natureza: a. Ciências", "natureza:  \na. Ciências"),
                          ("Ensino Fundamental a. 1°", "Ensino Fundamental  \na. 1°")] + [
    (f" {a}. {n} (", f"  \n{a}. {n} (") for a, n in (("b", "2°"), ("c", "3°"), ("d", "4°"), ("e", "5º"))]

# número: [(edição, começo da linha do título, tipo da publicação)], da mais antiga para a mais nova; o texto é o da
# última. "nota": aviso sobre a publicação.
RES = {
    # sem número: a política foi publicada sem número de resolução e saiu duas vezes seguidas na mesma edição; o corpo
    # (com as tabelas montadas à mão a partir do PDF) fica na pasta de fontes
    ("sn", "2026"): {"manual": "resolucoes-secel/2026/resolucao-secel-sn-2026.md", "arq": "4197-13-10-2026",
                     "paginas": (67, 81), "data": "2026-10-07",
                     "titulo": "Resolução SECEL sem número/2026 (Política de Educação Integral em Tempo Integral)",
                     "ementa": "Política de Educação Integral em Tempo Integral da Rede Municipal de Ensino de "
                               "Batayporã/MS.",
                     "nota": "O texto saiu duas vezes seguidas na mesma edição do Diário Oficial (páginas 67 a 81 e "
                             "81 a 96), sem número de resolução. A transcrição é da primeira."},
    ("001", "2026"): {"pubs": [("4008-12-01-2026", "Resolução SECEL nº 001/2026, 10 de janeiro", "publicação"),
                               ("4011-15-01-2026", "Republicada por incorreção Resolução SECEL nº 001/2026", "republicação")],
                      "anexos_graficos": "Os Anexos I e II (Calendário Escolar 2026 e Calendário Escolar da EJA 2026) são "
                                         "quadros de calendário e não foram transcritos."},
    ("002", "2026"): {"pubs": [("4042-02-03-2026", "Resolução SECEL nº 002/2026", "publicação")]},
    ("003", "2026"): {"pubs": [("4100-26-05-2026", "Resolução SECEL nº. 003-2026", "publicação")]},
    ("005", "2026"): {"pubs": [("4111-11-06-2026", "Resolução SECEL nº. 005-2026, de 10 de junho", "publicação")]},
    ("007", "2026"): {"pubs": [("4128-06-07-2026", "Resolução SECEL nº. 007-2026", "publicação")]},
    ("008", "2026"): {"pubs": [("4130-08-07-2026", "RESOLUÇÃO SECEL Nº 008", "publicação")]},
    ("010", "2026"): {"pubs": [("4136-16-07-2026", "Resolução SECEL Nº 010, de 15 de julho", "publicação")]},
    ("011", "2026"): {"pubs": [("4146-30-07-2026", "Resolução Secel nº. 011-2026", "publicação")]},
    ("012", "2026"): {"pubs": [("4170-02-09-2026", "Resolução SECEL Nº 010, de 01 de setembro", "publicação"),
                               ("4173-08-09-2026", "Republicação por incorreção Resolução SECEL Nº 012", "republicação")],
                      "nota": "Publicada primeiro com o número 010 (Diário nº 4170, de 02/09/2026) e republicada por "
                              "incorreção com o número 012."},
    ("013", "2026"): {"pubs": [("4174-09-09-2026", "Resolução SECEL nº. 013-2026", "publicação")]},
    ("014", "2026"): {"pubs": [("4175-10-09-2026", "Resolução SECEL nº. 014-2026", "publicação")]},
    ("015", "2026"): {"pubs": [("4191-02-10-2026", "RESOLUÇÃO/SECEL Nº 15, DE 1º DE OUTUBRO", "publicação")]},
    ("016", "2026"): {"pubs": [("4200-16-10-2026", "Resolução SECEL nº. 016-2026", "publicação")]},
    ("017", "2026"): {"pubs": [("4217-11-11-2026", "Resolução/SECEL Nº 017", "publicação")]},
    ("018", "2026"): {"pubs": [("4222-18-11-2026", "RESOLUÇÃO SECEL Nº 018/2026", "publicação")]},
    # 2021 (não foram encontradas as de nº 003 e 012)
    ("001", "2021"): {"pubs": [("2766-15-01-21", "Resolução SECEL nº. 001-2021", "publicação")]},
    ("002", "2021"): {"pubs": [("2769-20-01-21", "Resolução/SECEL n° 002/2021", "publicação")],
                      "fim_manual": "resolucoes-secel/2021/resolucao-secel-002-2021-anexo.md",
                      "nota": "A matriz curricular saiu primeiro sozinha, no Diário nº 2768, de 19/01/2021, pág. 47, e de "
                              "novo com a resolução, na pág. 46 do Diário nº 2769; nas duas ela cita a data de 11 de "
                              "janeiro de 2021. No art. 120, o "
                              "Diário traz “30 (trinta e dois)” nas letras b, c e d, e o texto pula do art. 129 para o art. "
                              "131. Revogada pela [Resolução SECEL "
                              "nº 003/2022](../2022/resolucao-secel-003-2022.md).",
                      "trocas": FORMULAS + [("natureza: a. Ciências", "natureza:  \na. Ciências")]},
    ("004", "2021"): {"pubs": [("2773-26-01-21", "Resolução SECEL nº. 004/2021", "publicação")],
                      "ementa": "Dispõe sobre: alterações nas lotações das servidoras públicas municipais efetivas, ocupantes de "
                                "cargos de: Secretárias de Escola, na Rede Municipal de Ensino.",
                      "nota": "Revogada pela [Resolução SECEL nº 006/2021](resolucao-secel-006-2021.md)."},
    ("005", "2021"): {"pubs": [("2773-26-01-21", "Resolução Secel nº. 005-2021", "publicação")],
                      "nota": "Revogada pela [Resolução SECEL nº 006/2021](resolucao-secel-006-2021.md)."},
    ("006", "2021"): {"pubs": [("2774-27-01-21", "Resolução SECEL nº. 006-2021", "publicação")],
                      "ementa": "Dispõe sobre a revogação das resoluções nºs. 004/2021, de 22 de janeiro de 2021 e 005/2021, "
                                "de 25 de janeiro de 2021.",
                      "trocas": [("as resoluções de nºs: 004/2021, de 22 de janeiro de 2021 e 05/2021, de 25 de janeiro de 2021",
                                  "as resoluções de nºs: [004/2021, de 22 de janeiro de 2021](resolucao-secel-004-2021.md) e "
                                  "[05/2021, de 25 de janeiro de 2021](resolucao-secel-005-2021.md)")]},
    ("007", "2021"): {"pubs": [("2796-02-03-21", "Resolução SECEL nº. 007/2021", "publicação")],
                      "ementa": "Dispõe sobre: alterações nas lotações das servidoras públicas municipais efetivas, ocupantes de "
                                "cargos de: Secretárias de Escola, na Rede Municipal de Ensino."},
    ("008", "2021"): {"pubs": [("2796-02-03-21", "Resolução Secel nº. 008-2021", "publicação")]},
    ("009", "2021"): {"pubs": [("2814-26-03-21", "Resolução SECEL nº. 009/2021", "publicação")],
                      "trocas": [("publicação, Batayporã-MS", "publicação,\n\nBatayporã-MS")]},
    ("010", "2021"): {"pubs": [("2816-30-03-21", "Resolução SECEL nº. 010/2021", "publicação")]},
    ("011", "2021"): {"pubs": [("2894-22-07-21", "Resolução SECEL nº. 011/2021", "publicação")]},
    ("013", "2021"): {"pubs": [("2947-07-10-21", "Resolução SECEL nº. 013/2021", "publicação")]},
    # 2022
    ("001", "2022"): {"pubs": [("3008-11-01-22", "Resolução SECEL nº 001 /2022", "publicação")],
                      "ementa": "Dispõe sobre o Calendário Escolar nas escolas da Rede Municipal de Ensino, para o ano de "
                                "2022, e dá outras providências.",
                      "nota": "O calendário citado no texto não saiu com esta publicação: está na [Resolução SECEL nº "
                              "004/2022](resolucao-secel-004-2022.md) (ensino regular) e na [Resolução SECEL nº 005/2022]"
                              "(resolucao-secel-005-2022.md) (EJA).",
                      "trocas": [("2022. Dispõe sobre o Calendário Escolar nas escolas da.**\n{ .centro }\n\nRede",
                                  "2022.**\n{ .centro }\n\nDispõe sobre o Calendário Escolar nas escolas da Rede")]},
    ("002", "2022"): {"pubs": [("3013-18-01-22", "Resolução SECEL nº 002/2022", "publicação")],
                      "trocas": [("Batayporã: Vanderley", "Batayporã:  \nVanderley")]},
    ("003", "2022"): {"pubs": [("3024-02-02-22", "Resolução/SECEL n° 003/2022", "publicação")],
                      "trocas": REGIME_2022 + [("SECEL n° 002/2021, 15 de janeiro de 2021",
                          "[SECEL n° 002/2021, 15 de janeiro de 2021](../2021/resolucao-secel-002-2021.md)")],
                      "nota": "A matriz curricular (Anexo I) citada no texto não saiu com esta publicação, e o Diário pula do "
                              "art. 129 para o art. 131."},
    # o calendário vem no meio do texto, antes do último artigo
    ("004", "2022"): {"manual": "resolucoes-secel/2022/resolucao-secel-004-2022.md", "arq": "3031-11-02-22",
                      "paginas": (56, 58), "data": "2022-02-10", "titulo": "Resolução SECEL nº 004/2022",
                      "ementa": "Dispõe sobre a republicação do Calendário Escolar nas escolas da Rede Municipal de "
                                "Ensino, para o ano de 2022, com as suas alterações e dá outras providências."},
    ("005", "2022"): {"pubs": [("3035-17-02-22", "Resolução SECEL nº 005/2022", "publicação")],
                      "anexos_graficos": "O Anexo I (Calendário Escolar E.J.A. 2022) é um quadro de calendário e não foi "
                                         "transcrito."},
    ("006", "2022"): {"pubs": [("3055-21-03-22", "Resolução/SECEL n° 006/2022", "publicação"),
                               ("3057-23-03-22", "Resolução/SECEL n° 006/2022", "nova publicação")],
                      "nota": "O texto é o da nova publicação no Diário nº 3057, de 23/03/2022, que incluiu o parágrafo "
                              "único do art. 18 (professor de apoio em tempo integral) e o do art. 22 (designação do "
                              "profissional da sala de apoio) e tirou do art. 22 a exigência de um ano de experiência em "
                              "Educação Especial.",
                      "trocas": CAPITULOS_AEE},
    ("007", "2022"): {"pubs": [("3078-26-04-22", "Resolução SECEL nº 007/2022", "publicação")]},
    ("008", "2022"): {"pubs": [("3094-18-05-22", "Resolução SECEL nº. 008/2022", "publicação")]},
    ("009", "2022"): {"pubs": [("3111-10-06-22", "Resolução/SECEL n° 009/2022", "publicação")],
                      "anexo_manual": ("MATRIZ CURRICULAR – ENSINO FUNDAMENTAL",
                                       "resolucoes-secel/2022/resolucao-secel-009-2022-anexo.md"),
                      "trocas": REGIME_2022, "nota": "O Diário pula do art. 129 para o art. 131."},
    ("010", "2022"): {"pubs": [("3139-22-07-22", "Resolução SECEL n° 010/2022", "publicação")]},
    ("011", "2022"): {"manual": "resolucoes-secel/2022/resolucao-secel-011-2022.md", "arq": "3152-10-08-22",
                      "paginas": (74, 79), "data": "2022-08-05", "titulo": "Resolução SECEL nº 011/2022",
                      "ementa": "Institui e aprova o Regimento Interno da Câmara de Vereadores Mirim.",
                      "nota": "Republicada por incorreção, com mudanças no regimento, pela [Resolução SECEL nº 003/2023]"
                              "(../2023/resolucao-secel-003-2023.md). O Diário pula do art. 9º para o art. 13."},
    ("012", "2022"): {"pubs": [("3152-10-08-22", "Resolução SECEL nº 012/2022", "publicação")],
                      "trocas": [("DURANTE A EXECUÇAO**\n{ .centro }\n\n**DO", "DURANTE A EXECUÇAO DO"),
                                 ("ao Art.\n\n14 da", "ao Art. 14 da")]},
    ("013", "2022"): {"pubs": [("3175-13-09-22", "Resolução SECEL nº 013/2022", "publicação")],
                      "trocas": [("Batayporã: Maurício", "Batayporã:  \nMaurício")]},
    ("001", "2023"): {"pubs": [("3271-01-02-2023", "Resolução SECEL nº 001/2023, 01 de fevereiro", "publicação"),
                               ("3273-03-02-2023", "REPUBLICAÇAO DO ANEXO II DA RESOLUÇÃO SECEL Nº 001/2023",
                                "republicação do Anexo II"),
                               ("3282-16-02-2023", "Resolução SECEL nº 001/2023, 01 de fevereiro", "nova publicação"),
                               ("3293-07-03-2023", "ANEXO II DA RESOLUÇÃO SECEL Nº 001/2023",
                                "nova publicação do Anexo II"),
                               ("3293-07-03-2023", "ANEXO I DA RESOLUÇÃO SECEL Nº 001/2023",
                                "nova publicação do Anexo I")],
                      "texto": 2, "fim_manual": "resolucoes-secel/2023/resolucao-secel-001-2023-anexos.md",
                      "nota": "O texto é o da nova publicação no Diário nº 3282, de 16/02/2023, que mudou dois artigos: "
                              "o art. 6º passou a contar como dia letivo também a atividade pedagógica complementar, e "
                              "a entrada em vigor (art. 21) passou de 1º de fevereiro para 15 de janeiro de 2023.",
                      "trocas": [("Resolução/SECEL nº 001/2022", "[Resolução/SECEL nº 001/2022]"
                                  "(../2022/resolucao-secel-001-2022.md)")]},
    ("002", "2023"): {"pubs": [("3327-26-04-2023", "Resolução SECEL nº 002/2023", "publicação")]},
    # regimento transcrito à mão: no Diário, os incisos saíram com números fora de ordem
    ("003", "2023"): {"manual": "resolucoes-secel/2023/resolucao-secel-003-2023.md", "arq": "3385-19-07-2023",
                      "paginas": (54, 58), "data": "2023-07-17", "tipo": "republicação",
                      "titulo": "Resolução SECEL nº 003/2023",
                      "ementa": "Republica por incorreção a Resolução nº 011/2022, de 05 de agosto de 2022, que instituiu "
                                "e aprovou o Regimento Interno da Câmara de Vereadores Mirim de Batayporã/MS.",
                      "nota": "Republica a [Resolução SECEL nº 011/2022](../2022/resolucao-secel-011-2022.md). "
                              "No Diário Oficial, vários incisos e alíneas saíram com números fora de ordem (“1.”, “9.”, "
                              "“1.”) no lugar dos algarismos romanos e das letras, e o texto passa do art. 9º para o "
                              "art. 11 e do art. 31 para o art. 33. A transcrição mantém a numeração publicada."},
    ("004", "2023"): {"pubs": [("3434-27-09-2023", "Resolução Secel nº. 004-2023", "publicação")],
                      "trocas": [("em contrário.  \nBatayporã", "em contrário.\n\nBatayporã")]},
    ("001", "2024"): {"pubs": [("3502-09-01-2024", "Resolução SECEL nº 001/2024", "publicação"),
                               ("3522-06-02-2024", "Republica por incorreção a Resolução SECEL nº 001/2024", "republicação"),
                               ("3530-19-02-2024", "Republica por incorreção a Resolução SECEL nº 001/2024", "republicação")],
                      "nota": "Republicada por incorreção duas vezes (Diário nº 3522, de 06/02/2024, e Diário nº 3530, de "
                              "19/02/2024), com mudanças nos dias do ano escolar e do ano letivo. O texto é o da última "
                              "republicação.",
                      "anexos_re": r"Anexo I{1,2}$",
                      "anexos_graficos": "Os Anexos I e II são quadros de calendário e não foram transcritos.",
                      # a Resolução 004/2024 deu nova redação ao caput e ao inciso IV do art. 3º
                      "trocas": [("\n\n**Art. 4º** Caracteriza",
                                  "\n\n!!! info \"Redação dada pela Resolução SECEL nº 004/2024\"\n"
                                  "    Nova redação do caput e do inciso IV deste artigo, dada pelo [art. 1º da Resolução "
                                  "SECEL nº 004/2024](resolucao-secel-004-2024.md):\n\n"
                                  "    Art. 3º O ano letivo de 2024, nas unidades escolares, terá a duração de 200 (duzentos) "
                                  "dias, dos quais 6,5% (seis e meio por cento) serão operacionalizados por meio de "
                                  "Atividades Pedagógicas Complementares (APC), sendo: (...)\n\n"
                                  "    IV- 04 (quatro) dias de Formação Continuada (FC). Passando a considerar como tal o dia "
                                  "29 (vinte e nove) de maio, anteriormente destinado à dia letivo sem operacionalização de "
                                  "APC.\n\n**Art. 4º** Caracteriza")]},
    ("002", "2024"): {"pubs": [("3546-13-03-2024", "Resolução/SECEL n° 002/2022", "publicação")],
                      "anexo_manual": ("MATRIZ CURRICULAR – ENSINO FUNDAMENTAL",
                                       "resolucoes-secel/2024/resolucao-secel-002-2024-anexo.md"),
                      "nota": "No Diário Oficial, o número saiu como 002/2022, com a data de 02 de fevereiro de 2024.",
                      "trocas": FORMULAS + [("Resolução/SECEL nº 009/2022", "[Resolução/SECEL nº 009/2022]"
                                             "(../2022/resolucao-secel-009-2022.md)")]},
    ("003", "2024"): {"pubs": [("3577-26-04-2024", "Resolução SECEL nº 003/2024", "publicação")]},
    # a nova redação do art. 3º da 001/2024 vai em citação, como nas leis que alteram outras
    ("004", "2024"): {"pubs": [("3589-15-05-2024", "Resolução SECEL nº 004/2024", "publicação")],
                      "trocas": [("\n\n**Art. 3º** O ano letivo de 2024", "\n\n> “Art. 3º O ano letivo de 2024"),
                                 ("\n\nIV- 04 (quatro) dias de Formação", "\n>\n> IV- 04 (quatro) dias de Formação"),
                                 ("sem operacionalização de APC.", "sem operacionalização de APC.”")]},
    ("005", "2024"): {"pubs": [("3647-06-08-2024", "Resolução Secel nº. 005-2024", "publicação")]},
    ("006", "2024"): {"pubs": [("3672-10-09-2024", "Resolução Secel nº. 006-2024", "publicação")]},
    ("007", "2024"): {"pubs": [("3726-28-11-2024", "Resolução SECEL nº 007/2024", "publicação")]},
    ("001", "2025"): {"pubs": [("3763-22-01-2025", "Resolução SECEL nº 001/2025, 21 de janeiro", "publicação"),
                               ("3766-27-01-2025", "Resolução SECEL nº 001/2025, 21 de janeiro", "republicação")],
                      "nota": "Republicada por incorreção no Diário nº 3766, de 27/01/2025: nos itens II a V "
                              "(distribuição dos bimestres), onde constou o ano de 2024, lê-se 2025.",
                      "anexos_graficos": "Os Anexos I e II (Calendário Escolar 2025 e Calendário Escolar da EJA 2025) são "
                                         "quadros de calendário e não foram transcritos.",
                      "trocas": [("disposição: a. ", "disposição:  \na. "), ("; b. 10 a 14", ";  \nb. 10 a 14"),
                                 ("; c. 17 de fev", ";  \nc. 17 de fev"), ("; d. 19 de dez", ";  \nd. 19 de dez"),
                                 (" - 54 dias III.", " - 54 dias  \nIII."), (" - 53 dias IV.", " - 53 dias  \nIV."),
                                 (" – 44 dias V.", " – 44 dias  \nV."), ("dias letivos II. 04", "dias letivos  \nII. 04")]},
    # o título não tem data: é a do fecho ("Batayporã/MS,12 de março de 2025")
    ("002", "2025"): {"pubs": [("3798-13-03-2025", "RESOLUÇÃO 002/2025", "publicação")], "data": "2025-03-12"},
    ("003", "2025"): {"pubs": [("3873-02-07-2025", "Resolução Secel nº. 003-2025", "publicação")]},
    ("004", "2025"): {"pubs": [("3878-09-07-2025", "Resolução SECEL nº 004/2025", "publicação")]},
    ("005", "2025"): {"pubs": [("3908-20-08-2025", "Resolução Secel nº. 005-2025", "publicação")]},
    ("006", "2025"): {"pubs": [("3927-16-09-2025", "Resolução Secel nº. 006-2025", "publicação")],
                      "trocas": [
                          ("REGULAMENTO INTERNO CAMPEONATO MUNICIPAL DE FUTEBOL AMADOR DE BATAYPORÃ/2025:  \nOBJETIVO:",
                           "**REGULAMENTO INTERNO CAMPEONATO MUNICIPAL DE FUTEBOL AMADOR DE BATAYPORÃ/2025**\n"
                           "{ .centro }\n\n**OBJETIVO:**"),
                          ("Vitória: 3 pontos Empate: 1 ponto Derrota: 0 ponto Capítulo",
                           "Vitória: 3 pontos  \nEmpate: 1 ponto  \nDerrota: 0 ponto\n\nCapítulo"),
                          ("medalhas Vice:", "medalhas  \nVice:"), ("medalhas 3º Lugar:", "medalhas  \n3º Lugar:"),
                          ("medalhas Artilheiro:", "medalhas  \nArtilheiro:"), ("troféu Goleiro", "troféu  \nGoleiro"),
                          ("troféu Melhor jogador: ", "troféu  \nMelhor jogador: "),
                          ("troféu Revelação:", "troféu  \nRevelação:"),
                          ("troféu Melhor jogador da final:", "troféu  \nMelhor jogador da final:"),
                          ("troféu Os valores", "troféu\n\nOs valores"),
                          ("4º colocado Jogo 2:", "4º colocado  \nJogo 2:"),
                          ("\nFase de Grupos\n", "\n**Fase de Grupos**\n"),
                          ("Fases Eliminatórias Quartas", "**Fases Eliminatórias**\n\nQuartas"),
                          ("Critérios de Desempate (fase de grupos) Maior",
                           "**Critérios de Desempate (fase de grupos)**\n\nMaior"),
                          ("campeonato.” Domingos: 15h00 e 17h00 Terças e Quartas: 19h00 Sábados:",
                           "campeonato.”\n\nDomingos: 15h00 e 17h00  \nTerças e Quartas: 19h00  \nSábados:"),
                          ("\nDisposições Finais\n", "\n**Disposições Finais**\n{ .centro }\n"),
                          ("publicação Batayporã/MS, 18 de agosto", "publicação\n\nBatayporã/MS, 18 de agosto")]},
    ("007", "2025"): {"pubs": [("3938-01-10-2025", "Resolução Secel nº. 007-2025", "publicação")]},
    ("008", "2025"): {"pubs": [("3966-10-11-2025", "Resolução SECEL nº 008/2025", "publicação")],
                      "data": "2025-11-07"},  # "07 novembro de 2025", sem o "de"
    ("009", "2025"): {"pubs": [("3994-19-12-2025", "Resolução/SECEL n° 009/2025", "publicação")],
                      # as matrizes do Anexo I, montadas à mão a partir do texto do Diário
                      "anexo_manual": ("Anexo I", "resolucoes-secel/2025/resolucao-secel-009-2025-anexo.md"),
                      "trocas": FORMULAS},
    ("010", "2025"): {"pubs": [("3995-22-12-2025", "Resolução/SECEL n° 010/2025", "publicação")], "titulos_numerados": True},
    ("011", "2025"): {"pubs": [("3995-22-12-2025", "Resolução/SECEL n° 011/2022", "publicação")],
                      "nota": "No Diário Oficial, o número saiu como 011/2022, com a data de 22 de dezembro de 2025.",
                      "trocas": CAPITULOS_AEE},
}
# começo do corpo, depois da ementa: "A SECRETÁRIA MUNICIPAL...", "A Secretaria Municipal...", "A professora Fernanda..."
CORPO = re.compile(r"^(A|O)\s+(SECRET|Secret|professora|Professora|PROFESSORA|Conselho|CONSELHO)")


def ano_arq(arq):
    """Ano da edição pelo nome do arquivo ("3517-30-01-2024" ou, até 2022, "3015-20-01-22"); pode ser outro que o
    da resolução (a 018/2022 do CMDCA saiu de novo em 2023)."""
    return "20" + re.search(r"(\d\d)$", arq).group(1)


def recorte(arq, inicio):
    """Linhas do título até "Matéria enviada por", sem cabeçalho e rodapé do Diário; e a página de cada linha."""
    ano = ano_arq(arq)
    linhas, pg, pags, dentro = [], None, [], False
    for l in (TEXTO / ano / "texto" / f"{arq}.txt").read_text().split("\n"):
        m = re.match(r"===== página (\d+) do Diário", l)
        if m:
            pg = int(m.group(1))
            continue
        s = l.strip()
        if not dentro and s.startswith(inicio):
            dentro = True
            s = re.sub(r"^(Republica(da|ção)? por incorreção\s+(da\s+|a\s+)?|RETIFICAÇÃO DA\s+)", "", s, flags=re.I)
        if not dentro:
            continue
        # "Matéria enviada por"; até 2019, "Publicado por:" e o código identificador
        if s.startswith("Matéria enviada por") or s == "Publicado por:":
            break
        # título partido antes do ano ("...DE 09 DE JANEIRO DE" / "2019", formato de 2019)
        if len(linhas) == 1 and re.fullmatch(r"\d{4}\.?", s) and re.search(r"\bDE$", linhas[0]):
            linhas[0] += " " + s
            continue
        if s and not extrair.LIXO.match(s):
            linhas.append(re.sub(r"\s{2,}", "  ", l.strip()) if len(re.split(r"\s{3,}", s)) >= 3 else s)
            pags.append(pg)
    assert linhas, (arq, inicio)
    return linhas, pags


def ementa(linhas):
    if SECAO.get("ementa_art1"):
        # sem ementa (resoluções dos conselhos): o texto do art. 1º ("Aprovar os Balancetes...")
        txt = re.sub(r"\s+", " ", " ".join(linhas))
        m = re.search(r"Art\.?\s*1\s*[º°o]?\s*[-–.]?\s*(.+?)(?:;|\.)?\s*Art\.?\s*2", txt)
        return m.group(1).strip().rstrip(";.") + "."
    k = next(i for i, l in enumerate(linhas) if i and CORPO.match(l))
    return re.sub(r"\s+", " ", " ".join(linhas[1:k])).strip().strip("“”\"").strip().rstrip(".") + "."


DIV = r"(?:TÍTULO|CAPÍTULO|SEÇÃO) [IVXLC]+"
DIVM = r"(?:Título|Capítulo|Capitulo|Seção) [IVXLC]+"
DIVX = r"Capítulo (?:Primeiro|Segundo|Terceiro|Quarto|Quinto|Sexto|Sétimo|Oitavo|Nono|Décimo)"


def divisoes(md):
    """"CAPÍTULO I" + "DAS DISPOSIÇÕES GERAIS" num título só, centralizado, como nas leis."""
    # "CAPÍTULO XII Dos Horários e Locais", na mesma linha e colado no fim de uma lista (Resolução 011/2026)
    md = re.sub(rf"(\S)  \n({DIV}) ([A-ZÀ-Ú][^\n]+)\n", r"\1\n\n**\2**  \n**\3**\n{ .centro }\n", md)
    # colado no fim de uma lista (Resolução 018/2026); às vezes com um travessão solto ("CAPÍTULO I –", 008/2025)
    md = re.sub(rf"(\S)  \n({DIV})(?: –)?\n", r"\1\n\n\2\n", md)
    md = re.sub(rf"(\S) ({DIV})\n\n(\*\*)", r"\1\n\n\2\n\n\3", md)  # colado no fim de um parágrafo (011/2026)
    md = re.sub(rf"(?m)^({DIV})\n\n\*\*(.+?)\*\*\n\{{ \.centro \}}", r"**\1**  \n**\2**\n{ .centro }", md)
    # em minúsculas, na mesma linha do nome: "Capítulo I Dos princípios..." (009/2025), às vezes vários juntos
    # ("Título III Do Regime Escolar Capítulo I Da Matrícula Seção I Princípios Gerais"); e por extenso, "Capítulo
    # Primeiro – Da Denominação e Participação" (regulamento da 006/2025)
    md = re.sub(rf"(\S)  \n((?:{DIVM}|{DIVX}) )", r"\1\n\n\2", md)
    # o primeiro artigo do capítulo na mesma linha ("Capítulo I – Do objetivo... Artigo 1º - ...", 031/2026 do CMAS)
    md = re.sub(rf"(?m)^((?:{DIVM}|{DIVX})\b[^\n]*?) (Art(?:igo|\.)\s*\d+\s*º)", r"\1\n\n\2", md)

    def minusc(m):
        partes = re.split(rf"\s(?=(?:Capítulo|Capitulo|Seção) [IVXLC]+ )", m.group(0))
        return "\n\n".join(re.sub(rf"^({DIVM}|{DIVX})\s*[–-]?\s*(.+?)\s*$", lambda p: f"**{p.group(1).replace('Capitulo', 'Capítulo')}**  \n**{p.group(2)}**\n{{ .centro }}", s) for s in partes) + "\n"
    md = re.sub(rf"(?m)^(?:{DIVM}|{DIVX}) [^\n]{{3,150}}$\n?", minusc, md)
    return re.sub(r"\*\*Art\. (\d+)\.\*\* - ([A-Z]) –", r"**Art. \1-\2** –", md)


MES_DIA = re.compile(r"(M[ÊE]S)\s+(DIA)\s+(HOR[ÁA]RIO)", re.I)
LINHA_MES = re.compile(r"([A-Za-zÇç]+)\s+(\d{1,2}/\d{1,2}/\d{4})\s+(.+)")


def calendario(linhas, pags):
    """Calendário de reuniões ("MÊS DIA HORÁRIO" e uma linha por mês) em tabela; no texto fica a marca §TABELAk§."""
    tabelas, i = [], 0
    while i < len(linhas):
        m = MES_DIA.fullmatch(linhas[i].strip())
        j = i + 1
        while m and j < len(linhas) and LINHA_MES.fullmatch(linhas[j].strip()):
            j += 1
        if m and j > i + 1:
            ls = [LINHA_MES.fullmatch(l.strip()).groups() for l in linhas[i + 1:j]]
            tabelas.append("\n".join([f"| {m.group(1)} | {m.group(2)} | {m.group(3)} |", "|---|---|---|"]
                                     + [f"| {a} | {b} | {re.sub(r'\s+', ' ', c)} |" for a, b, c in ls]))
            linhas = linhas[:i] + [f"§TABELA{len(tabelas) - 1}§"] + linhas[j:]
            pags = pags[:i] + [pags[i]] + pags[j:]
        i += 1
    return linhas, pags, tabelas


def hifens(s):
    def f(m):
        if m.group(1).lower() in ("vice", "representante"):
            return f"{m.group(1)}-{m.group(2)}"
        return m.group(1) + m.group(2) if m.group(2).islower() else m.group(0)
    return re.sub(r"\b(\w+)- (\w)", f, s)


def ementa_curta(e):
    """Só a primeira frase do art. 1º, sem a lista ou a tabela que vem depois ("...sendo como segue: MÊS DIA...")."""
    e = re.split(r"(?<=[a-zà-ú0-9)”])[.:]\s+(?=[A-ZÀ-Ú])", e)[0].rstrip(".:; ")
    e = re.sub(r",?\s*(sendo como segue|a saber|da seguinte forma|(os )?quais seguem abaixo relacionados)$", "", e)
    return e[0].upper() + e[1:] + "."


NOME_REPR = re.compile(r"^[A-ZÀ-Ú][^–\-]{3,60}?\s*[–-]+\s*(?:[–-]\s*)?[Rr]epresentante\b")


def listas_nomes(linhas):
    """Membros um por linha ("Fulana – Representante Titular da..."): a marca §§ guarda a quebra de linha."""
    return [("§§" + l if NOME_REPR.match(l.strip()) else l) for l in linhas]


def sem_cabecalho(linhas, pags):
    """Sem o cabeçalho do conselho depois do título ("CMAS – BATAYPORÃ-MS", "CONSELHO MUNICIPAL...", as leis), até o
    título repetido."""
    if not SECAO.get("cabecalho"):
        return linhas, pags
    norm = lambda x: re.sub(r"\W", "", x.lower())
    k = next((i for i in range(1, min(9, len(linhas))) if norm(linhas[i]).endswith(norm(linhas[0]))), 0)
    # o título repetido é o completo ("RETIFICAÇÃO DA RESOLUÇÃO..."; recorte() tira o "RETIFICAÇÃO DA" do primeiro)
    return linhas[k:k + 1] + linhas[k + 1:], pags[k:k + 1] + pags[k + 1:]


def pagina(n, ano, cfg):
    s = f"{SECAO['prefixo']}-{n}-{ano}"
    if cfg.get("manual"):
        return pagina_manual(s, ano, cfg)
    pubs, recs = [], []
    for arq, inicio, tipo in cfg["pubs"]:
        recs.append(recorte(arq, inicio))
        ini, fim = recs[-1][1][0], recs[-1][1][-1]
        data_ed = indice.json.loads((TEXTO / ano_arq(arq) / "atos" / f"{arq}.json").read_text())["data"]
        pubs.append({"diario": indice.ASSOMASUL, "edicao": int(arq[:4]), "data": data_ed, "tipo": tipo,
                     "pagina_inicial": ini, "pagina_final": fim, "arquivo_edicao": arq})
    # o texto é o da última publicação, ou o de cfg["texto"] (quando a última é uma errata)
    k_texto = cfg.get("texto", -1)
    linhas, pags = sem_cabecalho(*recs[k_texto])
    tit = f"{SECAO['nome']} nº {n}/{ano}"
    em = cfg.get("ementa") or ementa(linhas)
    if SECAO.get("listas"):
        em = hifens(em if cfg.get("ementa") else ementa_curta(em))
    # título em maiúsculas: "RESOLUÇÃO SECEL Nº 008, DE 08 DE JULHO DE 2026"
    data = cfg.get("data") or montar.data_do_titulo(linhas[0], ano) or montar.data_do_titulo(linhas[0].lower().replace("1º", "1"), ano)
    tabelas = []
    if SECAO.get("listas"):  # CMDCA: calendário em tabela e membros um por linha (as outras seções usam "trocas")
        ks = [i for i, l in enumerate(linhas) if not re.fullmatch(r"\d{1,3}/\d{2,4}", l.strip())]  # "25/193" (página)
        linhas, pags = [linhas[i] for i in ks], [pags[i] for i in ks]
        linhas, pags, tabelas = calendario(linhas, pags)
        linhas = listas_nomes(linhas)
    assert data, (tit, linhas[0])
    # anexos ("ANEXO ÚNICO", "ANEXO I"...): depois das assinaturas; cada um é montado como um texto à parte
    ks = [i for i, l in enumerate(linhas) if i and re.match(cfg.get("anexos_re", r"ANEXO\b"), l.strip())]
    if SECAO.get("cabecalho") and not ks:
        # anexo sem o nome "ANEXO" (resoluções dos conselhos): o que vem depois da assinatura do presidente
        a = next((i for i, l in enumerate(linhas) if re.match(r"(Vice-)?Presidente do Conselho", l)), None)
        if a is not None and a + 1 < len(linhas):
            ks = [a + 1]
    if cfg.get("anexo_manual"):
        marca, arq_anexo = cfg["anexo_manual"]
        ks = [next(i for i, l in enumerate(linhas) if i and l.strip() == marca)]
    md = montar.markdown(linhas[:ks[0]] if ks else linhas)
    if cfg.get("anexo_manual"):
        md += "\n" + (Path.home() / "Documents/leis-bataypora-fontes" / arq_anexo).read_text()
    if ks and cfg.get("anexos_graficos"):
        url = indice.link({**pubs[k_texto], "pagina_inicial": pags[ks[0]]})
        md += f"\n{cfg['anexos_graficos']} Veja na [publicação no Diário Oficial]({url}){indice.NOVA_ABA}.\n"
    elif ks and not cfg.get("anexo_manual"):
        for a, b in zip(ks, ks[1:] + [len(linhas)]):
            t = re.sub(r"\s+", " ", linhas[a]).strip().rstrip(".")
            if t in cfg.get("anexo_nota", {}):
                # anexo gráfico (fluxograma, quadro): só o título e um aviso com o link para a página do Diário
                url = indice.link({**pubs[k_texto], "pagina_inicial": pags[a]})
                md += (f"\n**{t}**\n{{ .centro }}\n\n{cfg['anexo_nota'][t]} Veja na [publicação no Diário Oficial]"
                       f"({url}){indice.NOVA_ABA}.\n")
                continue
            md += "\n" + montar.markdown(linhas[a:b]).replace(f"**{t}.**", f"**{t}**", 1)
    # a ementa entre aspas não termina em ponto ("...da diretora.”"): o corpo ("A Secretaria Municipal...") começa
    # outro parágrafo
    k = next((i for i, l in enumerate(linhas) if i and CORPO.match(l)), 1)
    corpo = re.sub(r"\s+", " ", linhas[k]).strip()[:40]
    md = md.replace(" " + corpo, "\n\n" + corpo, 1)
    # erratas e retificações "onde se lê / leia-se": o texto delas vai no fim da página
    for k in cfg.get("anexar", []):
        ad = montar.markdown(sem_cabecalho(*recs[k])[0])
        ad = re.sub(r"\s*\b(Onde se lê:|Leia-se:)\s*", r"\n\n**\1**\n\n", ad)
        md += "\n" + re.sub(r"(\S) (Batayporã\s*[–-]\s*MS,)", r"\1\n\n\2", ad)
    if cfg.get("fim_manual"):
        # retificação longa, montada à mão na pasta de fontes
        md += "\n" + (Path.home() / "Documents/leis-bataypora-fontes" / cfg["fim_manual"]).read_text()
    for k, tab in enumerate(tabelas):
        md = re.sub(rf"\s*§TABELA{k}§\s*", "\n\n" + tab + "\n\n", md)
    md = re.sub(r"\s*§§", "  \n", md)  # também no começo de parágrafo: a lista continua o parágrafo de antes
    if SECAO.get("listas"):  # palavra partida no fim da linha das colunas de 2020 ("Servi- ços", "vice- presidente")
        md = hifens(md)
    # colunas estreitas de 2019: "Lei Municipal n." no fim da linha não acaba o parágrafo
    md = re.sub(r"(\bn[º°]?\.)\n\n(\d)", r"\1 \2", md)
    for old, new in cfg.get("trocas", []):
        assert old in md, (tit, old)
        md = md.replace(old, new, 1)
    md = divisoes(md)
    if cfg.get("titulos_numerados"):
        # "1. FUNDAMENTAÇÃO LEGAL Esta Proposta..." (anexo da 010/2025): o título vai para uma linha própria
        md = re.sub(r"(?m)^(\d+(?:\.\d+)*\.?) ([A-ZÀ-Ú][A-ZÀ-Ú0-9 ,–()-]*[A-ZÀ-Ú)]) (?=[A-ZÀ-Ú][a-zà-ú])",
                    r"**\1 \2**\n\n", md)
    # links() é das portarias (docs/portarias/AAAA/), na mesma profundidade de docs/resolucoes-secel/AAAA/
    md = montar.links(md, ano, s)
    # "Lei Orgânica da Assistência Social" (LOAS, a Lei Federal nº 8.742/1993) não é a Lei Orgânica do Município
    md = re.sub(r"\[(Lei Orgânica)\]\([^)]*\)(?=\s+da\s+Assistência|\s+de\s+Assistência|\s*da\s+Assistência| da AS|\s*–\s*LOAS|\s*\(LOAS)", r"\1", md)
    return gravar(s, ano, tit, data, em, pubs, md, cfg)


def pagina_manual(s, ano, cfg):
    """Texto montado à mão na pasta de fontes (tabelas que a extração embaralha)."""
    arq = cfg["arq"]
    data_ed = indice.json.loads((TEXTO / ano_arq(arq) / "atos" / f"{arq}.json").read_text())["data"]
    ini, fim = cfg["paginas"]
    pubs = [{"diario": indice.ASSOMASUL, "edicao": int(arq[:4]), "data": data_ed, "tipo": cfg.get("tipo", "publicação"),
             "pagina_inicial": ini, "pagina_final": fim, "arquivo_edicao": arq}]
    if cfg.get("republicada"):  # a mesma resolução noutra edição: (arquivo, página inicial, página final, tipo)
        arq, ini, fim, tipo = cfg["republicada"]
        data_ed = indice.json.loads((TEXTO / ano_arq(arq) / "atos" / f"{arq}.json").read_text())["data"]
        pubs.append({"diario": indice.ASSOMASUL, "edicao": int(arq[:4]), "data": data_ed, "tipo": tipo,
                     "pagina_inicial": ini, "pagina_final": fim, "arquivo_edicao": arq})
    md = (Path.home() / "Documents/leis-bataypora-fontes" / cfg["manual"]).read_text()
    md = montar.links(md, ano, s)
    return gravar(s, ano, cfg["titulo"], cfg["data"], cfg["ementa"], pubs, md, cfg)


def gravar(s, ano, tit, data, em, pubs, md, cfg):
    if montar.baixar.omitir(md) != md:
        raise SystemExit(f"{tit}: o texto tem número de documento pessoal")
    cab = ["---", f'title: "{tit}"', f"data: {data}", f"ementa: {montar.yaml(em)}", f'orgao: "{SECAO["orgao"]}"', 'extracao: "Diário Oficial dos Municípios (Assomasul)"',
           "revisao: pendente"] + indice.yaml_front(pubs) + [
        "hide:", "  - toc", "---", "", f"# {tit}", "", f"> {em}", ""] + indice.linhas_md(pubs) + [
        '!!! warning "Aviso"', f"    {AVISO}", ""]
    if cfg.get("nota"):
        cab += ['!!! note "Publicação"', f"    {cfg['nota']}", ""]
    cab += [montar.MARCA, "", md]
    (SEC / ano).mkdir(exist_ok=True)
    (SEC / ano / f"{s}.md").write_text("\n".join(cab).rstrip("\n") + "\n")
    return s, data, em, indice.coluna(pubs)


def campo(fm, k):
    m = re.search(rf'^{k}: "?(.*?)"?$', fm, re.M)
    return m.group(1) if m else ""


def indice_secao():
    """Índice geral (tabela de anos), um índice por ano e o menu, como nas portarias."""
    por_ano = {}
    for p in SEC.glob(f"*/{SECAO['prefixo']}-*.md"):
        fm = p.read_text().split("\n---\n", 1)[0]
        pubs = [{"diario": indice.ASSOMASUL, "edicao": int(m.group(1)), "data": m.group(2), "tipo": m.group(4),
                 "pagina_inicial": int(re.findall(r"\d+", m.group(3))[0]),
                 "pagina_final": int(re.findall(r"\d+", m.group(3))[-1]), "arquivo_edicao": None}
                for m in re.finditer(r"  - diario: .*\n    edicao: (\d+)\n    data: (\S+)\n    paginas: \"(.*)\"\n"
                                     r"    tipo: \"(.*)\"", fm)]
        pub = indice.coluna(pubs) if pubs else (f"[PDF da prefeitura]({campo(fm, 'fonte_pdf')}){indice.NOVA_ABA}"
                                                 if campo(fm, "fonte_pdf") else "—")
        por_ano.setdefault(p.parent.name, []).append(
            (campo(fm, "data"), p.stem, campo(fm, "title"), campo(fm, "ementa").replace('\\"', '"'), pub))
    anos = sorted(por_ano, reverse=True)
    for ano in anos:
        linhas = sorted(por_ano[ano], reverse=True)
        out = ["---", f'title: "{SECAO["titulo"]} de {ano}"', "hide:", "  - toc", "---", "",
               f"# {SECAO['titulo']} de {ano}", "",
               "| Norma | Data | Ementa | Publicação |", "|---|---|---|---|"]
        out += [f"| [{t}]({s}.md) | {indice.br(d)} | {e} | {pub} |" for d, s, t, e, pub in linhas]
        (SEC / ano / "index.md").write_text("\n".join(out) + "\n")
        por_ano[ano] = linhas
    out = ["---", f'title: "{SECAO["titulo"]}"', "hide:", "  - toc", "---", "",
           f"# {SECAO['titulo']}", "",
           f"{SECAO['intro']}, separadas pelo ano de publicação. Escolha o ano no menu ou na tabela abaixo.", "",
           "| Ano | Resoluções |", "|---|---:|"]
    out += [f"| [{ano}]({ano}/index.md) | {len(por_ano[ano])} |" for ano in anos]
    (SEC / "index.md").write_text("\n".join(out) + "\n")
    # menu: o bloco do grupo "Resoluções da Educação (SECEL)" no zensical.toml, com um subgrupo por ano
    toml = RAIZ / "zensical.toml"
    t = toml.read_text()
    # entradas soltas (o menu antigo) ou subgrupos por ano, na indentação do índice; o "] }," do grupo fica
    d = SECAO["dir"]
    m = re.search(rf'(?m)^( *)"{d}/index\.md",\n(?:\1(?:  )?"{d}/[^"]+",\n'
                  r'|\1\{ "\d{4}" = \[\n|\1\] \},\n)*', t)
    ind = m.group(1)
    bloco = ind + f'"{d}/index.md",\n'
    for ano in anos:
        bloco += f'{ind}{{ "{ano}" = [\n{ind}  "{d}/{ano}/index.md",\n'
        bloco += "".join(f'{ind}  "{d}/{ano}/{s}.md",\n' for _, s, *_ in por_ano[ano])
        bloco += f"{ind}] }},\n"
    toml.write_text(t[:m.start()] + bloco + t[m.end():])

if __name__ == "__main__":
    for (n, ano), cfg in RES.items():
        pagina(n, ano, cfg)
    indice_secao()
    print(len(RES), "resoluções do Diário;", len(list(SEC.glob(f"*/{SECAO['prefixo']}-*.md"))), "na seção")
