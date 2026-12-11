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

CONSELHOS = {
    "cmas": {
        "secao": {"dir": "resolucoes-cmas", "prefixo": "resolucao-cmas", "nome": "Resolução CMAS",
                  "orgao": "Conselho Municipal de Assistência Social",
                  "titulo": "Resoluções do CMAS",
                  "intro": "Resoluções do Conselho Municipal de Assistência Social (CMAS) de Batayporã",
                  "ementa_art1": True, "cabecalho": True},
        "res": {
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
        },
    },
    "cms": {
        "secao": {"dir": "resolucoes-cms", "prefixo": "resolucao-cms", "nome": "Resolução CMS",
                  "orgao": "Conselho Municipal de Saúde",
                  "titulo": "Resoluções do CMS",
                  "intro": "Resoluções do Conselho Municipal de Saúde (CMS) de Batayporã",
                  "ementa_art1": True, "cabecalho": True},
        "res": {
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
