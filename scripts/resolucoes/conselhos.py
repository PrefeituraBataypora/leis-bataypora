"""Resoluções dos conselhos municipais transcritas do Diário Oficial dos Municípios (Assomasul).

Usa a montagem das resoluções da SECEL (secel_diario.py) com outra seção: cada conselho tem a sua pasta em docs/
(resolucoes-cmas/AAAA/resolucao-cmas-NNN-AAAA.md), o seu índice com a tabela de anos e o seu grupo no menu, dentro da aba
Resoluções. As resoluções dos conselhos não têm ementa: a do site é o texto do art. 1º. O cabeçalho do conselho que vem
depois do título ("CMAS – BATAYPORÃ-MS", "CONSELHO MUNICIPAL...", as leis de criação e o título repetido) sai.

Número repetido para outro ato: fica só o primeiro, como nas portarias, até o Diário corrigir. Ato de outro conselho
publicado com a sigla errada (a "Resolução CMAS Nº 001/2026" de 12/03/2026, que é do CMDM) vai para o conselho certo.

Uso: python3 scripts/resolucoes/conselhos.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import secel_diario as base  # noqa: E402

# anexo "Critérios técnicos para partilha do recurso do FEAS" (001/2022 e 001/2023): o título e a lista de "a" a "j"
TROCAS_FEAS = ([("CRITÉRIOS TÉCNICOS PARA PARTILHA DO RECURSO DO FUNDO ESTADUAL DE ASSISTÊNCIA "
           "SOCIAL – FEAS A Resolução",
           "**CRITÉRIOS TÉCNICOS PARA PARTILHA DO RECURSO DO FUNDO ESTADUAL DE ASSISTÊNCIA "
           "SOCIAL – FEAS**\n{ .centro }\n\nA Resolução"),
          ("Social” E tendo", "Social”\n\nE tendo"),
          ("critérios: a. executar", "critérios:\n\na. executar")]
         + [(f"{x} {a}. {b}", f"{x}  \n{a}. {b}") for x, a, b in (
             (";", "b", "estar"), (";", "c", "estar"), (";", "d", "estar"),
             (";", "e", "formalizar"), (".", "f", "obrigatoriamente"),
             (";", "g", "apresentar"), (";", "h", "apresentar"), (";", "i", "apresentar"),
             (";", "j", "apresentar"))])

CONSELHOS = {
    "cmas": {
        "secao": {"dir": "resolucoes-cmas", "prefixo": "resolucao-cmas", "nome": "Resolução CMAS",
                  "orgao": "Conselho Municipal de Assistência Social",
                  "titulo": "Resoluções do CMAS",
                  "intro": "Resoluções do Conselho Municipal de Assistência Social (CMAS) de Batayporã",
                  "ementa_art1": True, "cabecalho": True},
        "res": {
            # 2021
            ("001", "2021"): {"pubs": [("2776-29-01-21", "Resolução CMAS Nº 01/2021", "publicação")],
                              "trocas": TROCAS_FEAS},
            ("002", "2021"): {"manual": "resolucoes-cmas/2021/resolucao-cmas-002-2021.md", "arq": "2776-29-01-21",
                              "paginas": (137, 138), "data": "2021-01-28", "titulo": "Resolução CMAS nº 002/2021",
                              "ementa": "Aprovar o Plano de Ação e a Partilha dos recursos oriundos do Fundo Estadual de "
                                        "Assistência Social – FEAS para o exercício de 2021."},
            ("003", "2021"): {"manual": "resolucoes-cmas/2021/resolucao-cmas-003-2021.md", "arq": "2781-05-02-21",
                              "paginas": (65, 66), "data": "2021-02-04", "titulo": "Resolução CMAS nº 003/2021",
                              "ementa": "Fica definido o calendário anual das reuniões ordinárias de 2021 do Conselho Municipal de "
                                        "Assistência Social."},
            ("004", "2021"): {"pubs": [("2781-05-02-21", "Resolução CMAS Nº 04/2021", "publicação")],
                              "anexo_manual": ("ANEXO I", "resolucoes-cmas/2021/resolucao-cmas-004-2021-anexo.md")},
            ("005", "2021"): {"pubs": [("2781-05-02-21", "Resolução CMAS Nº 05/2021", "publicação")],
                              "anexo_manual": ("ANEXO I", "resolucoes-cmas/2021/resolucao-cmas-005-2021-anexo.md")},
            ("006", "2021"): {"pubs": [("2781-05-02-21", "Resolução CMAS Nº 06/2021", "publicação")],
                              "ementa": "Aprovar a reprogramação dos saldos existentes em 31 de dezembro de 2020 do recurso "
                                        "extraordinário/Incremento Temporário (Portaria MC nº 378, de 7 de maio de 2020; Portaria MC nº "
                                        "467 de 13 de agosto de 2020 e Portaria MC nº 601, de 29 de janeiro de 2021).",
                              "anexo_manual": ("ANEXO I", "resolucoes-cmas/2021/resolucao-cmas-006-2021-anexo.md"),
                              "trocas": [
                                  ('extraordinário/ Incremento',
                                   'extraordinário/Incremento'),
                              ]},
            ("007", "2021"): {"pubs": [("2781-05-02-21", "Resolução CMAS Nº 07/2021", "publicação")]},
            ("008", "2021"): {"pubs": [("2805-15-03-21", "Resolução CMAS Nº 08/2021", "publicação")]},
            ("009", "2021"): {"pubs": [("2805-15-03-21", "Resolução CMAS Nº 09/2021", "publicação")]},
            ("010", "2021"): {"pubs": [("2805-15-03-21", "Resolução CMAS Nº 10/2021", "publicação")]},
            ("011", "2021"): {"pubs": [("2805-15-03-21", "Resolução CMAS Nº 11/2021", "publicação")],
                              "ementa": "Substitui membros da Comissão Temática de Orçamento e Financiamento da Assistência Social.",
                              "trocas": [
                                  ('– Coordenadora Maria',
                                   '– Coordenadora  \nMaria'),
                                  ('– Relatora Danielli',
                                   '– Relatora  \nDanielli'),
                                  ('(não gov.) Flavia',
                                   '(não gov.)  \nFlavia'),
                              ]},
            ("012", "2021"): {"pubs": [("2813-25-03-21", "Resolução CMAS Nº 12/2021", "publicação")],
                              "ementa": "Substitui conselheira representante da Secretaria Municipal de Administração, Finanças e "
                                        "Planejamento no Conselho."},
            ("013", "2021"): {"pubs": [("2813-25-03-21", "Resolução CMAS Nº 13/2021", "publicação")]},
            ("014", "2021"): {"pubs": [("2824-12-04-21", "Resolução CMAS Nº 14/2021", "publicação")]},
            ("015", "2021"): {"pubs": [("2832-23-04-21", "Resolução CMAS Nº 15/2021", "publicação")]},
            ("016", "2021"): {"pubs": [("2847-14-05-21", "Resolução CMAS Nº 16/2021", "publicação")]},
            ("017", "2021"): {"pubs": [("2877-29-06-21", "Resolução CMAS Nº 17/2021", "publicação")]},
            ("018", "2021"): {"pubs": [("2877-29-06-21", "Resolução CMAS Nº 18/2021", "publicação")],
                              "ementa": "Convoca a XII Conferência Municipal de Assistência Social, a realizar-se no dia 19 de agosto de "
                                        "2021, e institui a Comissão Organizadora.",
                              "trocas": [
                                  ('Assistência Social:\n\nDireito',
                                   'Assistência Social: Direito'),
                                  ('– Assistência Social Ingryt',
                                   '– Assistência Social  \nIngryt'),
                                  ('Representante Entidades Tatiane',
                                   'Representante Entidades  \nTatiane'),
                                  ('– Assistência Social Jecilene',
                                   '– Assistência Social  \nJecilene'),
                                  ('- Administração Marilza',
                                   '- Administração  \nMarilza'),
                                  ('Representante Entidades Maria',
                                   'Representante Entidades  \nMaria'),
                              ]},
            ("019", "2021"): {"pubs": [("2885-09-07-21", "Resolução CMAS Nº 19/2021", "publicação")],
                              "ementa": "Substitui conselheiras representantes da Secretaria Municipal de Saúde no Conselho."},
            ("020", "2021"): {"pubs": [("2885-09-07-21", "Resolução CMAS Nº 20/2021", "publicação")]},
            ("021", "2021"): {"pubs": [("2885-09-07-21", "Resolução CMAS Nº 21/2021", "publicação")]},
            ("022", "2021"): {"pubs": [("2885-09-07-21", "Resolução CMAS Nº 22/2021", "publicação")],
                              "ementa": "Aprovar o Relatório de Gestão do exercício de 2020 da Secretaria Municipal de Assistência "
                                        "Social de Batayporã/MS.",
                              "trocas": [
                                  ('Batayporã/ MS',
                                   'Batayporã/MS'),
                              ]},
            ("023", "2021"): {"pubs": [("2926-08-09-21", "Resolução CMAS Nº 23/2021", "publicação")]},
            ("024", "2021"): {"pubs": [("2933-17-09-21", "Resolução CMAS Nº 24/2021", "publicação")],
                              "anexo_manual": ("ANEXO I", "resolucoes-cmas/2021/resolucao-cmas-024-2021-anexo.md")},
            ("025", "2021"): {"pubs": [("2933-17-09-21", "Resolução CMAS Nº 25/2021", "publicação")],
                              "anexo_manual": ("ANEXO I", "resolucoes-cmas/2021/resolucao-cmas-025-2021-anexo.md")},
            ("026", "2021"): {"pubs": [("2933-17-09-21", "Resolução CMAS Nº 26/2021", "publicação")],
                              "anexo_manual": ("ANEXO I", "resolucoes-cmas/2021/resolucao-cmas-026-2021-anexo.md")},
            ("027", "2021"): {"pubs": [("2948-08-10-21", "Resolução CMAS Nº 27/2021", "publicação")]},
            ("028", "2021"): {"pubs": [("2948-08-10-21", "Resolução CMAS Nº 28/2021", "publicação")],
                              "ementa": "Substitui conselheira representante da Secretaria Municipal de Administração, Finanças e "
                                        "Planejamento no Conselho."},
            ("029", "2021"): {"pubs": [("2993-17-12-21", "Resolução CMAS Nº 29/2021", "publicação")]},
            ("030", "2021"): {"pubs": [("3000-29-12-21", "Resolução CMAS Nº 30/2021", "publicação")]},
            # 2022
            ("001", "2022"): {"pubs": [("3015-20-01-22", "Resolução CMAS Nº 01/2022", "publicação")],
                              "trocas": TROCAS_FEAS + [("Presidente do\n\nConselho", "Presidente do Conselho")]},
            ("002", "2022"): {"manual": "resolucoes-cmas/2022/resolucao-cmas-002-2022.md", "arq": "3015-20-01-22",
                              "paginas": (47, 48), "republicada": ("3021-28-01-22", 116, 116, "republicação"),
                              "data": "2022-01-13", "titulo": "Resolução CMAS nº 002/2022",
                              "ementa": "Aprovar o Plano de Ação e a Partilha dos recursos oriundos do Fundo Estadual de "
                                        "Assistência Social – FEAS para o exercício de 2022.",
                              "nota": "Saiu primeiro com o número 02/2021 no título (Diário nº 3015, de 20/01/2022) e foi "
                                      "republicada por incorreção com o número 02/2022."},
            ("003", "2022"): {"pubs": [("3016-21-01-22", "Resolução CMAS Nº 03/2022", "publicação")],
                              "ementa": "Fica eleita a diretoria do Conselho Municipal de Assistência Social - CMAS para o mandato "
                                        "de 23/10/2021 a 22/10/2022 (recondução).",
                              "trocas": [("Almeida Vice-Presidente", "Almeida  \nVice-Presidente")]},
            ("005", "2022"): {"pubs": [("3018-25-01-22", "Resolução CMAS Nº 05/2022", "publicação")],
                              "nota": "O número 05/2022 saiu de novo em outra resolução, de 3 de fevereiro de 2022, que aprova o "
                                      "Demonstrativo da Gestão SUAS do Governo Federal – IGD/SUAS exercício 2020 (Diário nº 3034, de "
                                      "16/02/2022, pág. 78). Não foi encontrada correção do número nem resolução com o número 04/2022. "
                                      "O fecho publicado desta diz “24 de janeiro de 2020”."},
            ("006", "2022"): {"manual": "resolucoes-cmas/2022/resolucao-cmas-006-2022.md", "arq": "3037-21-02-22",
                              "paginas": (73, 73), "data": "2022-02-18", "titulo": "Resolução CMAS nº 006/2022",
                              "ementa": "Fica definido o calendário anual das reuniões ordinárias de 2022 do Conselho Municipal de "
                                        "Assistência Social."},
            ("007", "2022"): {"pubs": [("3051-15-03-22", "Resolução CMAS Nº 07/2022", "publicação")]},
            ("008", "2022"): {"pubs": [("3054-18-03-22", "Resolução CMAS Nº 08/2022", "publicação")]},
            ("009", "2022"): {"pubs": [("3076-22-04-22", "Resolução CMAS Nº 09/2022", "publicação")]},
            ("010", "2022"): {"pubs": [("3095-19-05-22", "Resolução CMAS Nº 10/2022", "publicação")]},
            ("011", "2022"): {"pubs": [("3102-30-05-22", "Resolução CMAS Nº 11/2022", "publicação")]},
            ("012", "2022"): {"pubs": [("3145-01-08-22", "Resolução CMAS Nº 12/2022", "publicação")]},
            ("013", "2022"): {"pubs": [("3145-01-08-22", "Resolução CMAS Nº 13/2022", "publicação")],
                              "ementa": "Aprovar o Plano de Aplicação Financeira dos recursos Extraordinários do SUAS para Incremento "
                                        "Temporário (Portaria MC nº 751, de 21 de fevereiro de 2022)."},
            ("014", "2022"): {"pubs": [("3163-25-08-22", "Resolução CMAS Nº 14/2022", "publicação")],
                              "nota": "O título e o fecho publicados dizem 8 de julho de 2022, mas a reunião que a aprovou foi em 25 de "
                                      "julho de 2022."},
            ("015", "2022"): {"pubs": [("3191-05-10-22", "Resolução CMAS Nº 15/2022", "publicação")]},
            ("016", "2022"): {"pubs": [("3191-05-10-22", "Resolução CMAS Nº 16/2022", "publicação")]},
            ("017", "2022"): {"pubs": [("3233-09-12-22", "Resolução CMAS Nº 17/2022", "publicação")]},
            ("018", "2022"): {"pubs": [("3233-09-12-22", "Resolução CMAS Nº 18/2022", "publicação")]},
            ("019", "2022"): {"pubs": [("3233-09-12-22", "Resolução CMAS Nº 19/2022", "publicação")]},
            ("020", "2022"): {"pubs": [("3233-09-12-22", "Resolução CMAS Nº 20/2022", "publicação")],
                              "ementa": "Nomear a mesa diretora do Conselho Municipal de Assistência Social para o mandato de 23 de "
                                        "outubro de 2022 a 22 de outubro de 2023.",
                              "nota": "O título publicado diz “08 de dezembro de 2022” e o fecho, “02 de dezembro de 2022”; a data aqui "
                                      "é a do título."},
            ("001", "2023"): {"pubs": [("3262-19-01-2023", "Resolução CMAS Nº 01/2023", "publicação")],
                              "trocas": TROCAS_FEAS
                                        + [("Assistência Social\n{ .centro }\n\nPortaria nº 164",
                                            "Assistência Social  \nPortaria nº 164")]},
            ("002", "2023"): {"pubs": [("3262-19-01-2023", "Resolução CMAS Nº 02/2023", "publicação")],
                              "anexo_manual": ("ANEXO I", "resolucoes-cmas/2023/resolucao-cmas-002-2023-anexo.md")},
            ("003", "2023"): {"pubs": [("3304-22-03-2023", "Resolução CMAS Nº 03/2023", "publicação")]},
            ("004", "2023"): {"pubs": [("3304-22-03-2023", "Resolução CMAS Nº 04/2023", "publicação")]},
            ("005", "2023"): {"pubs": [("3304-22-03-2023", "Resolução CMAS Nº 05/2023", "publicação")]},
            ("006", "2023"): {"pubs": [("3304-22-03-2023", "Resolução CMAS Nº 06/2023", "publicação")],
                              "data": "2023-02-17",
                              "nota": "O título publicado diz “17 de março de 2023”, mas o fecho é de 17 de fevereiro de 2023, um dia "
                                      "depois da reunião que a aprovou; a data aqui é a do fecho."},
            ("007", "2023"): {"pubs": [("3304-22-03-2023", "Resolução CMAS Nº 07/2023", "publicação")]},
            ("008", "2023"): {"pubs": [("3305-23-03-2023", "Resolução CMAS Nº 08/2023", "publicação")]},
            ("009", "2023"): {"pubs": [("3327-26-04-2023", "Resolução CMAS Nº 09/2023", "publicação")]},
            ("010", "2023"): {"pubs": [("3327-26-04-2023", "Resolução CMAS Nº 10/2023", "publicação")]},
            ("011", "2023"): {"pubs": [("3327-26-04-2023", "Resolução CMAS Nº 11/2023", "publicação")]},
            ("012", "2023"): {"pubs": [("3335-09-05-2023", "Resolução CMAS Nº 12/2023", "publicação")],
                              "ementa": "Convoca a XIII Conferência Municipal de Assistência Social, a realizar-se no dia 16 de junho de "
                                        "2023, e institui a Comissão Organizadora.",
                              "trocas": [("forma:\n\nMarcia", "forma:\n\n- Marcia")]
                                        + [(f" {n}", f"\n- {n}") for n in (
                                            "Adriana da Anunciação", "Cristiane Ramos", "Marilza de Souza",
                                            "Patrícia Schulz", "Deise Grasielle")]},
            ("013", "2023"): {"pubs": [("3335-09-05-2023", "Resolução CMAS Nº 13/2023", "publicação")],
                              "ementa": "Substitui conselheiras representantes da Secretaria Municipal de Saúde no Conselho."},
            ("014", "2023"): {"pubs": [("3348-26-05-2023", "Resolução CMAS Nº 14/2023", "publicação")],
                              "ementa": "Aprovar sem ressalvas a programação nº 500200120230001, no valor de R$ 150.000,00, e a programação "
                                        "nº 500200120230002, no valor de R$ 50.000,00.",
                              "nota": "O número 14/2023 saiu de novo em outra resolução, de 30 de junho de 2023, que aprova a alteração do "
                                      "Plano de Aplicação Financeira dos recursos do FNAS/2023 (Diário nº 3373, de 03/07/2023, págs. 92 a "
                                      "93). Não foi encontrada correção do número no Diário Oficial."},
            ("015", "2023"): {"pubs": [("3373-03-07-2023", "Resolução CMAS Nº 15/2023", "publicação")]},
            ("016", "2023"): {"pubs": [("3373-03-07-2023", "Resolução CMAS Nº 16/2023", "publicação")]},
            ("017", "2023"): {"pubs": [("3392-28-07-2023", "Resolução CMAS Nº 17/2023", "publicação")]},
            ("018", "2023"): {"pubs": [("3392-28-07-2023", "Resolução CMAS Nº 18/2023", "publicação")]},
            ("019", "2023"): {"pubs": [("3398-07-08-2023", "Resolução CMAS Nº 19/2023", "publicação")]},
            ("020", "2023"): {"pubs": [("3405-16-08-2023", "Resolução CMAS Nº 19/2023", "publicação"),
                                       ("3406-17-08-2023", "Republica por incorreção - Resolução CMAS Nº 20/2023",
                                        "republicação")],
                              "nota": "Publicada primeiro com o número 19/2023 e a data de 04 de agosto no título (Diário "
                                      "nº 3405, de 16/08/2023) e republicada por incorreção com o número 20/2023.",
                              "trocas": [("**- Resolução", "**Resolução")]},
            ("021", "2023"): {"pubs": [("3405-16-08-2023", "Resolução CMAS Nº 21/2023", "publicação")]},
            ("022", "2023"): {"pubs": [("3407-18-08-2023", "Resolução CMAS Nº 22/2023", "publicação")]},
            ("023", "2023"): {"pubs": [("3474-28-11-2023", "Resolução CMAS Nº 23/2023", "publicação")]},
            ("024", "2023"): {"pubs": [("3474-28-11-2023", "Resolução CMAS Nº 24/2023", "publicação")]},
            ("001", "2024"): {"pubs": [("3517-30-01-2024", "Resolução CMAS Nº 01/2024", "publicação")],
                              "trocas": [("FEAS A Resolução da Comissão", "FEAS**\n{ .centro }\n\nA Resolução da Comissão"),
                                         ("\nCRITÉRIOS TÉCNICOS PARA PARTILHA", "\n**CRITÉRIOS TÉCNICOS PARA PARTILHA"),
                                         ("Social” E tendo", "Social”\n\nE tendo"),
                                         ("seguintes critérios: executar", "seguintes critérios:\n\n- executar"),
                                         ("con- tinuada", "continuada"),
                                         ("du- rante", "durante"),
                                         ("Assistência Social\n{ .centro }\n\nPortaria nº 164, de 11 de junho de 2021\n{ .centro }", "Assistência Social  \nPortaria nº 164, de 11 de junho de 2021\n{ .centro }"),
                                         ("; estar obrigatoriamente inscrita", ";\n- estar obrigatoriamente inscrita"),
                                         ("; estar devidamente cadastrada no Cadastro", ";\n- estar devidamente cadastrada no Cadastro"),
                                         ("; estar devidamente cadastrada no Rede", ";\n- estar devidamente cadastrada no Rede"),
                                         ("; formalizar junto", ";\n- formalizar junto"),
                                         ("2014. obrigatoriamente deverão", "2014.\n- obrigatoriamente deverão"),
                                         ("; apresentar Plano", ";\n- apresentar Plano"),
                                         ("; apresentar relatórios", ";\n- apresentar relatórios"),
                                         ("; apresentar relatório anual", ";\n- apresentar relatório anual"),
                                         ("; apresentar prestação", ";\n- apresentar prestação")]},
            ("002", "2024"): {"pubs": [("3517-30-01-2024", "Resolução CMAS Nº 02/2024", "publicação"),
                                       ("3541-05-03-2024", "Resolução CMAS Nº 02/2024", "nova publicação")],
                              "texto": 0,
                              "anexo_manual": ("ANEXO I", "resolucoes-cmas/2024/resolucao-cmas-002-2024-anexo.md"),
                              "nota": "Saiu de novo no Diário nº 3541, de 05/03/2024, com o mesmo número e a mesma data, "
                                      "mas com outro texto: o art. 1º aprova só a partilha dos recursos do FEAS (“ANEXO "
                                      "I”), o plano de aplicação não saiu e a partilha, ainda com o título “ANEXO II”, prevê "
                                      "27 famílias atendidas pelo CRAS, em vez de 15. O texto aqui é o da primeira "
                                      "publicação."},
            ("003", "2024"): {"pubs": [("3517-30-01-2024", "Resolução CMAS Nº 03/2024", "publicação")]},
            ("004", "2024"): {"pubs": [("3517-30-01-2024", "Resolução CMAS Nº 04/2024", "publicação")]},
            ("005", "2024"): {"pubs": [("3517-30-01-2024", "Resolução CMAS Nº 05/2024", "publicação")]},
            ("006", "2024"): {"pubs": [("3517-30-01-2024", "Resolução CMAS Nº 06/2024", "publicação")]},
            ("007", "2024"): {"pubs": [("3517-30-01-2024", "Resolução CMAS Nº 07/2024", "publicação")]},
            ("008", "2024"): {"pubs": [("3519-01-02-2024", "Resolução CMAS Nº 08/2024", "publicação")]},
            ("009", "2024"): {"pubs": [("3519-01-02-2024", "Resolução CMAS Nº 09/2024", "publicação")]},
            ("010", "2024"): {"pubs": [("3519-01-02-2024", "Resolução CMAS Nº 10/2024", "publicação")]},
            ("011", "2024"): {"pubs": [("3555-26-03-2024", "Resolução CMAS Nº 11/2024", "publicação")]},
            ("012", "2024"): {"pubs": [("3555-26-03-2024", "Resolução CMAS Nº 12/2024", "publicação")]},
            ("013", "2024"): {"pubs": [("3557-28-03-2024", "Resolução CMAS Nº 13/2024", "publicação"),
                                       ("3586-10-05-2024", "Resolução CMAS Nº 13/2024", "nova publicação")],
                              "texto": 0,
                              "nota": "Saiu de novo, com o mesmo texto, no Diário nº 3586, de 10/05/2024."},
            ("014", "2024"): {"pubs": [("3562-05-04-2024", "Resolução CMAS Nº 14/2024", "publicação")]},
            ("015", "2024"): {"pubs": [("3562-05-04-2024", "Resolução CMAS Nº 15/2024", "publicação")]},
            ("016", "2024"): {"pubs": [("3562-05-04-2024", "Resolução CMAS Nº 16/2024", "publicação")]},
            ("017", "2024"): {"pubs": [("3635-19-07-2024", "Resolução CMAS Nº 17/2024", "publicação")]},
            ("018", "2024"): {"pubs": [("3662-27-08-2024", "Resolução CMAS Nº 18/2024", "publicação")]},
            ("019", "2024"): {"pubs": [("3715-11-11-2024", "Resolução CMAS Nº 19/2024", "publicação")]},
            ("020", "2024"): {"pubs": [("3715-11-11-2024", "Resolução CMAS Nº 20/2024", "publicação")]},
            ("021", "2024"): {"pubs": [("3739-17-12-2024", "Resolução CMAS Nº 21/2024", "publicação")]},
            ("022", "2024"): {"pubs": [("3739-17-12-2024", "Resolução CMAS Nº 22/2024", "publicação")]},
            ("023", "2024"): {"pubs": [("3739-17-12-2024", "Resolução CMAS Nº 23/2024", "publicação")]},
            ("024", "2024"): {"pubs": [("3739-17-12-2024", "Resolução CMAS Nº 24/2024", "publicação")]},
            ("025", "2024"): {"pubs": [("3739-17-12-2024", "Resolução CMAS Nº 25/2024", "publicação")],
                              "ementa": "Nomeia a mesa diretora do Conselho para o mandato de 04 de dezembro de 2024 a 03 de "
                                        "dezembro de 2025."},
            ("001", "2025"): {"pubs": [("3763-22-01-2025", "Resolução CMAS Nº 01/2025", "publicação")]},
            ("002", "2025"): {"pubs": [("3763-22-01-2025", "Resolução CMAS Nº 02/2025", "publicação")]},
            ("003", "2025"): {"pubs": [("3763-22-01-2025", "Resolução CMAS Nº 03/2025", "publicação")]},
            ("004", "2025"): {"pubs": [("3763-22-01-2025", "Resolução CMAS Nº 04/2025", "publicação")]},
            ("005", "2025"): {"pubs": [("3810-31-03-2025", "Resolução CMAS Nº 05/2025", "publicação")]},
            ("006", "2025"): {"pubs": [("3810-31-03-2025", "Resolução CMAS Nº 06/2025", "publicação")]},
            ("007", "2025"): {"pubs": [("3810-31-03-2025", "Resolução CMAS Nº 07/2025", "publicação")]},
            ("008", "2025"): {"pubs": [("3810-31-03-2025", "Resolução CMAS Nº 08/2025", "publicação")]},
            ("009", "2025"): {"pubs": [("3810-31-03-2025", "Resolução CMAS Nº 09/2025", "publicação")]},
            ("010", "2025"): {"pubs": [("3835-08-05-2025", "Resolução CMAS Nº 10/2025", "publicação")],
                              "ementa": "Institui a Comissão Organizadora da XIV Conferência Municipal de Assistência Social.",
                              "trocas": [(" (gov.) Tatiane Henrique", " (gov.)\n- Tatiane Henrique"),
                                         (" (gov.) Alessandra", " (gov.)\n- Alessandra"),
                                         ("Sociedade Civil) Tatiane", "Sociedade Civil)\n- Tatiane"),
                                         ("seguinte forma:\n\nAdriana", "seguinte forma:\n\n- Adriana")]},
            ("011", "2025"): {"pubs": [("3863-17-06-2025", "Resolução CMAS Nº 11/2025", "publicação"),
                                       ("3865-20-06-2025", "AVISO DE ANULAÇÃO DE PUBLICAÇÃO", "aviso de anulação da publicação")],
                              "texto": 0,
                              "nota": "A publicação no Diário nº 3863 foi tornada sem efeito pelo próprio Conselho, por aviso "
                                      "de anulação publicado no Diário nº 3865, de 20/06/2025. Não foi encontrada nova "
                                      "publicação desta resolução."},
            ("012", "2025"): {"pubs": [("3886-21-07-2025", "Resolução CMAS Nº 12/2025", "publicação")]},
            ("013", "2025"): {"pubs": [("3939-02-10-2025", "Resolução CMAS Nº 13/2025", "publicação")]},
            ("014", "2025"): {"pubs": [("3980-01-12-2025", "Resolução CMAS Nº 14/2025", "publicação")]},
            ("015", "2025"): {"pubs": [("3980-01-12-2025", "Resolução CMAS Nº 15/2025", "publicação")]},
            ("016", "2025"): {"pubs": [("3980-01-12-2025", "Resolução CMAS Nº 16/2025", "publicação")]},
            ("017", "2025"): {"pubs": [("3989-12-12-2025", "Resolução CMAS Nº 17/2025", "publicação")],
                              # a assinatura saiu antes da data
                              "trocas": [("Adriana Tavares da Anunciação Presidente do Conselho Municipal de Assistência "
                                          "Social\n\n**Batayporã/MS, 11 de dezembro de 2025**\n{ .centro }",
                                          "Batayporã/MS, 11 de dezembro de 2025.\n\nAdriana Tavares da Anunciação  \n"
                                          "Presidente do Conselho Municipal de Assistência Social\n{ .centro }")]},
            ("018", "2025"): {"pubs": [("3989-12-12-2025", "Resolução CMAS Nº 18/2025", "publicação")],
                              # a assinatura saiu antes da data
                              "trocas": [("Adriana Tavares da Anunciação Presidente do Conselho Municipal de Assistência "
                                          "Social\n\n**Batayporã/MS, 11 de dezembro de 2025**\n{ .centro }",
                                          "Batayporã/MS, 11 de dezembro de 2025.\n\nAdriana Tavares da Anunciação  \n"
                                          "Presidente do Conselho Municipal de Assistência Social\n{ .centro }")]},
            ("001", "2026"): {"pubs": [("4019-27-01-2026", "Resolução CMAS Nº 01/2026", "publicação")]},
            ("002", "2026"): {"pubs": [("4019-27-01-2026", "Resolução CMAS Nº 02/2026", "publicação"),
                                       ("4020-28-01-2026", "Resolução CMAS Nº 02/2026", "republicação"),
                                       ("4042-02-03-2026", "Errata da Resolução CMAS Nº 02/2026", "errata")],
                              "texto": 1, "anexar": [2],
                              "anexo_manual": ("PARTILHA DE RECURSOS ORIUNDOS DO FEAS PARA O EXERCÍCIO DE 2025",
                                               "resolucoes-cmas/2026/resolucao-cmas-002-2026-anexo.md"),
                              "nota": "Publicada sem o anexo no Diário nº 4019 e de novo, com o Anexo I, no Diário nº "
                                      "4020. A errata do Diário nº 4042, de 02/03/2026, corrige o título do anexo: onde "
                                      "se lê “exercício de 2025”, leia-se “exercício de 2026”."},
            ("003", "2026"): {"pubs": [("4019-27-01-2026", "Resolução CMAS Nº 03/2026", "publicação")]},
            ("004", "2026"): {"pubs": [("4019-27-01-2026", "Resolução CMAS Nº 04/2026", "publicação"),
                                       ("4042-02-03-2026", "Segunda Errata da Resolução CMAS Nº 04/2026", "errata")],
                              "texto": 0, "anexar": [1],
                              "nota": "No Diário nº 4020, de 28/01/2026, saiu com o número desta resolução o texto da "
                                      "Resolução nº 02/2026, com a mesma tabela de partilha do FEAS. A “Segunda Errata da "
                                      "Resolução CMAS Nº 04/2026” (Diário nº 4042, de 02/03/2026) corrige o título dessa "
                                      "tabela de 2025 para 2026. O texto aqui é o da publicação no Diário nº 4019."},
            ("005", "2026"): {"pubs": [("4019-27-01-2026", "Resolução CMAS Nº 05/2026", "publicação")]},
            ("007", "2026"): {"pubs": [("4051-13-03-2026", "Resolução CMAS Nº 07/2026", "publicação")]},
            ("008", "2026"): {"pubs": [("4051-13-03-2026", "Resolução CMAS Nº 08/2026", "publicação")]},
            ("009", "2026"): {"pubs": [("4051-13-03-2026", "Resolução CMAS Nº 09/2026", "publicação")]},
            ("010", "2026"): {"pubs": [("4051-13-03-2026", "Resolução CMAS Nº 010/2026", "publicação")]},
            ("011", "2026"): {"pubs": [("4051-13-03-2026", "Resolução CMAS Nº 11/2026", "publicação")],
                              "trocas": [("Mês Dia Hora Janeiro 23/01/2026 8h Fevereiro 24/02/2026 8h Março 12/03/2026 8h Abril 22/04/2026 8h Maio 21/05/2026 8h Junho 25/06/2026 8h julho 23/07/2026 8h Agosto 20/08/2026 8h Setembro 24/09/2026 8h Outubro 22/10/2026 8h Novembro 26/11/2026 8h Dezembro 15/12/2026 8h",
                                          "| Mês | Dia | Hora |\n|---|---|---|\n| Janeiro | 23/01/2026 | 8h |\n| Fevereiro | 24/02/2026 | 8h |\n| Março | 12/03/2026 | 8h |\n| Abril | 22/04/2026 | 8h |\n| Maio | 21/05/2026 | 8h |\n| Junho | 25/06/2026 | 8h |\n| julho | 23/07/2026 | 8h |\n| Agosto | 20/08/2026 | 8h |\n| Setembro | 24/09/2026 | 8h |\n| Outubro | 22/10/2026 | 8h |\n| Novembro | 26/11/2026 | 8h |\n| Dezembro | 15/12/2026 | 8h |\n")]},
            ("012", "2026"): {"pubs": [("4069-09-04-2026", "Resolução CMAS Nº 12/2026", "publicação")]},
            ("013", "2026"): {"pubs": [("4082-29-04-2026", "Resolução CMAS Nº 013/2026", "publicação")]},
            ("014", "2026"): {"pubs": [("4082-29-04-2026", "Resolução CMAS Nº 14/2026", "publicação"),
                                       ("4132-10-07-2026", "RETIFICAÇÃO DA RESOLUÇÃO CMAS Nº14/2026", "retificação")],
                              "data": "2026-04-28", "texto": 0, "anexar": [1],
                              "trocas": [("FEAS, do exercício 2025.\n\n**Art. 2º**",
                                          "FEAS, do exercício 2025.\n\n!!! info \"Retificado no Diário nº 4132\"\n"
                                          "    A retificação publicada no Diário nº 4132, de 10/07/2026, deu nova redação a "
                                          "este artigo e acrescentou um parágrafo único (veja o fim da página).\n\n"
                                          "**Art. 2º**")],
                              "nota": "Retificada no Diário nº 4132, de 10/07/2026, que deu nova redação ao art. 1º. "
                                      "A retificação está no fim da página."},
            ("015", "2026"): {"pubs": [("4083-30-04-2026", "Resolução CMAS Nº 15/2026", "publicação")]},
            ("016", "2026"): {"pubs": [("4083-30-04-2026", "Resolução CMAS Nº 16/2026", "publicação")]},
            ("017", "2026"): {"pubs": [("4083-30-04-2026", "Resolução CMAS Nº 17/2026", "publicação")]},
            ("018", "2026"): {"pubs": [("4099-25-05-2026", "Resolução CMAS Nº 18/2026", "publicação")],
                              "trocas": [("\n2. I - Serviços", "\nI - Serviços"), ("\n3. II - Equipes", "\nII - Equipes")]},
            ("019", "2026"): {"pubs": [("4122-26-06-2026", "Resolução CMAS Nº 19/2026", "publicação")]},
            ("020", "2026"): {"pubs": [("4137-17-07-2026", "Resolução CMAS Nº 20/2026", "publicação")]},
            ("021", "2026"): {"pubs": [("4137-17-07-2026", "Resolução CMAS Nº 21/2026", "publicação")]},
            ("022", "2026"): {"pubs": [("4140-22-07-2026", "Resolução CMAS Nº 22/2026", "publicação")],
                              "trocas": [("disposições em contrário Batayporã,21 de julho",
                                          "disposições em contrário\n\nBatayporã,21 de julho")]},
            ("023", "2026"): {"pubs": [("4141-23-07-2026", "Resolução CMAS Nº 23/2026", "publicação")]},
            ("024", "2026"): {"pubs": [("4141-23-07-2026", "Resolução CMAS Nº 24/2026", "publicação")]},
            ("025", "2026"): {"pubs": [("4144-28-07-2026", "Resolução CMAS Nº 25/2026", "publicação")],
                              # o plano de aplicação, montado à mão a partir do texto do Diário
                              "anexo_manual": ("ANEXO I", "resolucoes-cmas/2026/resolucao-cmas-025-2026-anexo.md")},
            ("026", "2026"): {"pubs": [("4172-04-09-2026", "Resolução CMAS Nº 26/2026", "publicação")]},
            ("027", "2026"): {"pubs": [("4208-28-10-2026", "Resolução CMAS Nº 27/2026", "publicação"),
                                       ("4209-29-10-2026", "Republicação por Incorreção da Resolução CMAS Nº 27/2026",
                                        "republicação")],
                              "ementa": "Dispõe sobre os critérios e prazos para a concessão dos Benefícios Eventuais "
                                        "no âmbito municipal do Sistema Único de Assistência Social (SUAS).",
                              "nota": "Saiu duas vezes seguidas no Diário nº 4208 e foi republicada por incorreção no "
                                      "Diário nº 4209, de 29/10/2026. O texto é o da republicação.",
                              "anexo_nota": {"ANEXO II": "O Anexo II (fluxo municipal para concessão de benefícios "
                                                         "eventuais em situações atendidas pelo CREAS) é um fluxograma e "
                                                         "não foi transcrito."},
                              "trocas": [("MARIA APARECIDA MELO DA SILVA Coordenadora CIB/MS CONCEIÇÃO ISABEL AIVI DE "
                                          "FIGUEIREDO COEGEMAS/MS Fontes de conferência:",
                                          "MARIA APARECIDA MELO DA SILVA  \nCoordenadora CIB/MS\n\n"
                                          "CONCEIÇÃO ISABEL AIVI DE FIGUEIREDO  \nCOEGEMAS/MS\n\nFontes de conferência:")]},
            ("028", "2026"): {"pubs": [("4224-23-11-2026", "Resolução CMAS Nº 028/2026", "publicação")]},
            ("029", "2026"): {"pubs": [("4224-23-11-2026", "Resolução CMAS Nº 029/2026", "publicação")],
                              "trocas": [("Representante da OSC - APAE Alessandra Vanessa Sanches Rodrigues PRESIDENTE "
                                          "Representante dos Trabalhadores do SUAS Tatiane do Espírito Santo de Almeida Sá "
                                          "COORDENADORA Representante dos Usuários do SUAS Zelinda Munhoz Segóvia RELATORA",
                                          "| Representação | Nome | Função |\n|---|---|---|\n"
                                          "| Representante da OSC - APAE | Alessandra Vanessa Sanches Rodrigues | PRESIDENTE |\n"
                                          "| Representante dos Trabalhadores do SUAS | Tatiane do Espírito Santo de Almeida Sá | "
                                          "COORDENADORA |\n"
                                          "| Representante dos Usuários do SUAS | Zelinda Munhoz Segóvia | RELATORA |")]},
            ("030", "2026"): {"pubs": [("4224-23-11-2026", "RESOLUÇÃO CMAS Nº 30", "publicação"),
                                       ("4228-27-11-2026", "RETIFICAÇÃO DA RESOLUÇÃO CMAS Nº 30", "retificação")],
                              "texto": 0, "fim_manual": "resolucoes-cmas/2026/resolucao-cmas-030-2026-retificacao.md",
                              "anexos_graficos": "O Anexo I (requerimento de habilitação) é um formulário em branco e "
                                                 "não foi transcrito.",
                              "trocas": [("\n\n**Art. 6º** A documentação",
                                          "\n\n!!! info \"Retificado no Diário nº 4228\"\n    A retificação publicada no "
                                          "Diário nº 4228, de 27/11/2026, deu nova redação a este artigo (veja o fim da "
                                          "página).\n\n**Art. 6º** A documentação"),
                                         ("\n\n**Art. 7º** A direção",
                                          "\n\n!!! info \"Retificado no Diário nº 4228\"\n    A retificação publicada no "
                                          "Diário nº 4228, de 27/11/2026, deu nova redação a este artigo e prorrogou o prazo "
                                          "para 01/12/2026 (veja o fim da página).\n\n**Art. 7º** A direção")],
                              "nota": "Retificada no Diário nº 4228, de 27/11/2026, que deu nova redação aos arts. 5º e "
                                      "6º e incluiu os Anexos II, III e IV. A retificação está no fim da página."},
            ("031", "2026"): {"pubs": [("4225-24-11-2026", "RESOLUÇÃO CMAS Nº 31/2026", "publicação")],
                              "ementa": "Regimento Interno Eleitoral da Assembleia Geral Extraordinária dos órgãos e "
                                        "entidades não governamentais de Assistência Social.",
                              "trocas": [("ASSEMBLEIA GERAL EXTRAORDINÁRIA DOS ÓRGÃOS E ENTIDADES NÃO GOVERNAMENTAIS DE "
                                          "ASSISTÊNCIA SOCIAL REGIMENTO INTERNO ELEITORAL A Comissão",
                                          "**ASSEMBLEIA GERAL EXTRAORDINÁRIA DOS ÓRGÃOS E ENTIDADES NÃO GOVERNAMENTAIS DE "
                                          "ASSISTÊNCIA SOCIAL**  \n**REGIMENTO INTERNO ELEITORAL**\n{ .centro }\n\n"
                                          "A Comissão")]},
            ("032", "2026"): {"pubs": [("4229-30-11-2026", "Resolução CMAS Nº 32/2026", "publicação")]},
            ("033", "2026"): {"pubs": [("4229-30-11-2026", "Resolução CMAS Nº 33/2026", "publicação")]},
            ("034", "2026"): {"pubs": [("4235-08-12-2026", "Resolução CMAS Nº 34/2026", "publicação")],
                              "ementa": "Nomeia os membros do Conselho Municipal de Assistência Social para a Gestão 2026/2028, com mandato de 08/12/2026 a 07/12/2028.",
                              "trocas": [("da |Sociedade", "da Sociedade"),
                                         ("REPRESENTANTES GOVERNAMENTAIS SECRETARIA", "**REPRESENTANTES GOVERNAMENTAIS**\n\nSECRETARIA"),
                                         ("REPRESENTANTES NÃO GOVERNAMENTAIS TRABALHADORES",
                                          "\n**REPRESENTANTES NÃO GOVERNAMENTAIS**\n\nTRABALHADORES"),
                                         ("SOCIAL Associação de Amigos", "SOCIAL  \nAssociação de Amigos"),
                                         ("de Lima Associação de Pais", "de Lima  \nAssociação de Pais")]},
            ("035", "2026"): {"pubs": [("4243-18-12-2026", "Resolução CMAS Nº 35/2026", "publicação")],
                              "ementa": "Nomeia a mesa diretora do Conselho Municipal de Assistência Social, com mandato de 08/12/2026 a 07/12/2028.",
                              "trocas": [("do SUAS Vice Presidente", "do SUAS  \nVice Presidente")]},
        },
    },
    "cms": {
        "secao": {"dir": "resolucoes-cms", "prefixo": "resolucao-cms", "nome": "Resolução CMS",
                  "orgao": "Conselho Municipal de Saúde",
                  "titulo": "Resoluções do CMS",
                  "intro": "Resoluções do Conselho Municipal de Saúde (CMS) de Batayporã",
                  "ementa_art1": True, "cabecalho": True},
        "res": {
            ("003", "2023"): {"manual": "resolucoes-cms/2023/resolucao-cms-003-2023.md", "arq": "3453-26-10-2023",
                              "paginas": (270, 270), "data": "2023-10-16", "titulo": "Resolução CMS nº 003/2023",
                              "ementa": "Aprovar as comissões permanentes constituídas pelo pleno.",
                              "nota": "O título traz a data de 16 de outubro de 2023; o fecho e a homologação, 26 de "
                                      "outubro de 2023."},
            ("004", "2023"): {"manual": "resolucoes-cms/2023/resolucao-cms-004-2023.md", "arq": "3453-26-10-2023",
                              "paginas": (270, 271), "data": "2023-10-16", "titulo": "Resolução CMS nº 004/2023",
                              "ementa": "Aprovar a Comissão temporária para revisão da lei de criação e regimento interno do Conselho Municipal de Saúde.",
                              "nota": "O título traz a data de 16 de outubro de 2023; o fecho e a homologação, 26 de "
                                      "outubro de 2023."},
            ("007", "2023"): {"manual": "resolucoes-cms/2023/resolucao-cms-007-2023.md", "arq": "3490-20-12-2023",
                              "paginas": (68, 68), "data": "2023-12-13", "titulo": "Resolução CMS nº 007/2023",
                              "ementa": "Aprovar a PAS - Programação Anual de Saúde de 2024."},
            ("008", "2023"): {"manual": "resolucoes-cms/2023/resolucao-cms-008-2023.md", "arq": "3490-20-12-2023",
                              "paginas": (67, 68), "data": "2023-12-13", "titulo": "Resolução CMS nº 008/2023",
                              "ementa": "Aprovar a reestruturação da lei de criação do Conselho Municipal de Saúde."},
            ("002", "2026"): {"manual": "resolucoes-cms/2026/resolucao-cms-002-2026.md", "arq": "4032-13-02-2026",
                              "paginas": (73, 73), "data": "2026-02-11", "titulo": "Resolução CMS nº 002/2026",
                              "ementa": "Aprovar o Balanço Geral do Fundo Municipal de Saúde ano de 2025."},
            ("005", "2026"): {"manual": "resolucoes-cms/2026/resolucao-cms-005-2026.md", "arq": "4070-10-04-2026",
                              "paginas": (71, 71), "data": "2026-04-08", "titulo": "Resolução CMS nº 005/2026",
                              "ementa": "Nomear a Mesa Diretora do Conselho Municipal de Saúde."},
            ("006", "2026"): {"manual": "resolucoes-cms/2026/resolucao-cms-006-2026.md", "arq": "4070-10-04-2026",
                              "paginas": (71, 72), "data": "2026-04-09", "titulo": "Resolução CMS nº 006/2026",
                              "ementa": "Aprovar o relatório de gestão – RAG -2025.",
                              "nota": "O título publicado diz “09 de abril de 2025”, mas a resolução é de 2026 (número 006/2026, aprovada em 08/04/2026 e homologada em 09/04/2026); a data aqui é 09/04/2026."},
            ("007", "2026"): {"manual": "resolucoes-cms/2026/resolucao-cms-007-2026.md", "arq": "4070-10-04-2026",
                              "paginas": (72, 72), "data": "2026-04-08", "titulo": "Resolução CMS nº 007/2026",
                              "ementa": "Aprovar a Comissão temporária para organização da 10ª Conferência Municipal de Saúde, vigência de 120 dias."},
            ("008", "2026"): {"manual": "resolucoes-cms/2026/resolucao-cms-008-2026.md", "arq": "4078-23-04-2026",
                              "paginas": (103, 104), "data": "2026-04-17", "titulo": "Resolução CMS nº 008/2026",
                              "ementa": "Aprovar membros da Comissão de Criação do Conselho Local, comissão temporária com vigência de 120 dias."},
            ("009", "2026"): {"manual": "resolucoes-cms/2026/resolucao-cms-009-2026.md", "arq": "4078-23-04-2026",
                              "paginas": (104, 104), "data": "2026-04-17", "titulo": "Resolução CMS nº 009/2026",
                              "ementa": "Aprovar novo membro da Comissão de Controle Social, Comunicação/Divulgação e Informação em Saúde."},
            ("010", "2026"): {"manual": "resolucoes-cms/2026/resolucao-cms-010-2026.md", "arq": "4101-27-05-2026",
                              "paginas": (124, 124), "data": "2026-05-14", "titulo": "Resolução CMS nº 010/2026",
                              "ementa": "Aprovar a realização da 10ª Conferência Municipal de Saúde, a ser realizada no dia 01 de julho de 2026, no horário das 07h às 13h, nas dependências da Câmara Municipal de Batayporã."},
            ("012", "2026"): {"manual": "resolucoes-cms/2026/resolucao-cms-012-2026.md", "arq": "4113-15-06-2026",
                              "paginas": (81, 81), "data": "2026-06-10", "titulo": "Resolução CMS nº 012/2026",
                              "ementa": "Aprovar o Protocolo de Atendimento de casos suspeitos de Dengue e Chikungunya: Rede de Atenção em Saúde - Atenção Primária a Saúde e Pronto Socorro Médico."},
            ("013", "2026"): {"manual": "resolucoes-cms/2026/resolucao-cms-013-2026.md", "arq": "4121-25-06-2026",
                              "paginas": (41, 41), "data": "2026-06-23", "titulo": "Resolução CMS nº 013/2026",
                              "ementa": "Aprovar a realização da Pré-Conferência Municipal de Saúde, a ser realizada em 25 de junho de 2026."},
            ("014", "2026"): {"manual": "resolucoes-cms/2026/resolucao-cms-014-2026.md", "arq": "4121-25-06-2026",
                              "paginas": (41, 42), "data": "2026-06-23", "titulo": "Resolução CMS nº 014/2026",
                              "ementa": "Aprovar o Regimento da 10ª Conferência Municipal de Saúde, com o tema: ‘Saúde, Democracia, Soberania e SUS: Cuidar do Povo e Cuidar do Brasil’."},
            ("015", "2026"): {"manual": "resolucoes-cms/2026/resolucao-cms-015-2026.md", "arq": "4139-21-07-2026",
                              "paginas": (36, 36), "data": "2026-07-15", "titulo": "Resolução CMS nº 015/2026",
                              "ementa": "Aprovar o Relatório da Pré Conferência do Conselho Local."},
            ("016", "2026"): {"manual": "resolucoes-cms/2026/resolucao-cms-016-2026.md", "arq": "4139-21-07-2026",
                              "paginas": (36, 37), "data": "2026-07-15", "titulo": "Resolução CMS nº 016/2026",
                              "ementa": "Aprovar o Relatório da 10º Conferência Municipal de Saúde."},
            ("020", "2026"): {"manual": "resolucoes-cms/2026/resolucao-cms-020-2026.md", "arq": "4179-16-09-2026",
                              "paginas": (76, 77), "data": "2026-09-09", "titulo": "Resolução CMS nº 020/2026",
                              "ementa": "Aprovar a alteração da destinação do valor de R$ 400.000,00 da ação VII para a ação IV da Proposta de Custeio da Atenção Primária à Saúde – PAP nº 63000740922202600."},
            ("024", "2026"): {"manual": "resolucoes-cms/2026/resolucao-cms-024-2026.md", "arq": "4238-11-12-2026",
                              "paginas": (43, 43), "data": "2026-12-09", "titulo": "Resolução CMS nº 024/2026",
                              "ementa": "Aprovar o Calendário de Reuniões Ordinarias e Reuniões da Mesa Diretora pré estabelecidas pelo pleno."},
        },
    },
    "cmdm": {
        "secao": {"dir": "resolucoes-cmdm", "prefixo": "resolucao-cmdm", "nome": "Resolução CMDM",
                  "orgao": "Conselho Municipal dos Direitos da Mulher",
                  "titulo": "Resoluções do CMDM",
                  "intro": "Resoluções do Conselho Municipal dos Direitos da Mulher (CMDM) de Batayporã",
                  "ementa_art1": True, "cabecalho": True},
        "res": {
            ("001", "2020"): {"manual": "resolucoes-cmdm/2020/resolucao-cmdm-001-2020.md", "arq": "2693-25-09-20",
                              "paginas": (60, 61), "data": "2020-09-09", "titulo": "Resolução CMDM nº 001/2020",
                              "ementa": "Mandato dos novos membros do Conselho Municipal dos Direitos da Mulher (09/09/2020 a 08/09/2022) e as representações do Conselho."},
            ("002", "2020"): {"pubs": [("2693-25-09-20", "Resolução CMDM n° 02/2020", "publicação")],
                              "ementa": "Ficam eleitos para período de 09/09/2020 a 08/09/2022; a nova diretoria do Conselho Municipal dos Direitos da Mulher."},
            ("001", "2024"): {"pubs": [("3550-19-03-2024", "RESOLUÇÃO CMDM Nº 01/2024", "publicação")]},
            ("002", "2024"): {"pubs": [("3700-21-10-2024", "RESOLUÇÃO CMDM Nº 02/2024", "publicação")],
                              "ementa": "Aprovar o Balanço Geral do Fundo Municipal dos Direitos da Mulher – FMDM correspondente aos meses de janeiro/2024 a junho/2024."},
            ("003", "2024"): {"manual": "resolucoes-cmdm/2024/resolucao-cmdm-003-2024.md", "arq": "3700-21-10-2024",
                              "paginas": (38, 38), "data": "2024-10-16", "titulo": "Resolução CMDM nº 003/2024",
                              "ementa": "Aprovar a criação de uma Comissão Permanente para elaboração, implantação e acompanhamento do Protocolo Municipal de atenção às mulheres em situação de violência no município de Batayporã/MS."},
            ("004", "2024"): {"manual": "resolucoes-cmdm/2024/resolucao-cmdm-004-2024.md", "arq": "3700-21-10-2024",
                              "paginas": (38, 38), "data": "2024-10-16", "titulo": "Resolução CMDM nº 004/2024",
                              "ementa": "Aprovar alteração do Regimento Interno (art. 16, § 4º): as reuniões ordinárias passam a ser a cada dois meses."},
            # publicada como "Resolução CMAS Nº 001/2026", mas é do CMDM (cabeçalho, texto e assinatura)
            ("001", "2026"): {"pubs": [("4054-18-03-2026", "Resolução CMAS Nº 001/2026, de 12 de março", "publicação")],
                              "nota": "Publicada no Diário Oficial com o título “Resolução CMAS Nº 001/2026”, mas é do "
                                      "Conselho Municipal dos Direitos da Mulher (cabeçalho, texto e assinatura)."},
            ("002", "2026"): {"pubs": [("4063-31-03-2026", "RESOLUÇÃO CMDM Nº 002/2026", "publicação")]},
            ("003", "2026"): {"manual": "resolucoes-cmdm/2026/resolucao-cmdm-003-2026.md", "arq": "4139-21-07-2026",
                              "paginas": (37, 37), "data": "2026-07-20", "titulo": "Resolução CMDM nº 003/2026",
                              "ementa": "Tornar pública a minuta de anteprojeto de lei que altera a redação da Lei Municipal do Conselho Municipal dos Direitos da Mulher - CMDM."},
            ("005", "2026"): {"manual": "resolucoes-cmdm/2026/resolucao-cmdm-005-2026.md", "arq": "4201-19-10-2026",
                              "paginas": (38, 40), "data": "2026-10-16", "titulo": "Resolução CMDM nº 005/2026",
                              "ementa": "Fica aprovado o Regimento Interno do Comitê Municipal Interinstitucional de Prevenção, Assistência, Garantia de Direitos, Combate e Enfrentamento às Violências contra Mulheres, que segue anexo."},
            ("006", "2026"): {"manual": "resolucoes-cmdm/2026/resolucao-cmdm-006-2026.md", "arq": "4204-22-10-2026",
                              "paginas": (85, 85), "data": "2026-10-21", "titulo": "Resolução CMDM nº 006/2026",
                              "ementa": "Homologar os membros indicados pelas instituições que compõem o Comitê Municipal Interinstitucional de Prevenção, Assistência, Garantia de Direitos, Combate e Enfrentamento às Violências contra Mulheres."},
            ("007", "2026"): {"manual": "resolucoes-cmdm/2026/resolucao-cmdm-007-2026.md", "arq": "4207-27-10-2026",
                              "paginas": (45, 45), "data": "2026-10-26", "titulo": "Resolução CMDM nº 007/2026",
                              "ementa": "Nomear a mesa diretora do Comitê Municipal Interinstitucional de Prevenção, Assistência, Garantia de Direitos, Combate e Enfrentamento às Violências contra Mulheres, com mandato de 22 de outubro de 2026 a 21 de outubro de 2028."},
            ("008", "2026"): {"manual": "resolucoes-cmdm/2026/resolucao-cmdm-008-2026.md", "arq": "4240-15-12-2026",
                              "paginas": (42, 43), "data": "2026-12-14", "titulo": "Resolução CMDM nº 008/2026",
                              "ementa": "Aprovar os Balancetes mensais de janeiro a novembro de 2026 do Fundo Municipal dos Direitos da Mulher."},
            ("009", "2026"): {"manual": "resolucoes-cmdm/2026/resolucao-cmdm-009-2026.md", "arq": "4240-15-12-2026",
                              "paginas": (43, 43), "data": "2026-12-14", "titulo": "Resolução CMDM nº 009/2026",
                              "ementa": "Fica definido o calendário anual de reuniões ordinária de 2027 do Conselho Municipal dos Direitos da Mulher - CMDM."},
        },
    },
}


def montar(sigla):
    c = CONSELHOS[sigla]
    base.SECAO = c["secao"]
    base.SEC = base.DOCS / c["secao"]["dir"]
    for (n, ano), cfg in c["res"].items():
        base.pagina(n, ano, cfg)
    base.indice_secao()
    print(sigla.upper(), len(c["res"]), "resoluções")


if __name__ == "__main__":
    for sigla in sys.argv[1:] or CONSELHOS:
        montar(sigla)
