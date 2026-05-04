
from flask import Flask, render_template_string, request, redirect, url_for, session, flash, abort
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3, random, urllib.parse
from datetime import datetime
from pathlib import Path

app = Flask(__name__)
app.secret_key = "app-7ano-bncc-local"
DB_PATH = Path(__file__).parent / "data" / "app.db"

SUBJECTS = [
{"id":"portugues","nome":"Língua Portuguesa","area":"Linguagens","icone":"📚","cor":"#2563eb","desc":"Leitura, gêneros, gramática, argumentação e produção textual.","lessons":[("Leitura e interpretação de textos","Identificar tema, inferências, finalidade e ponto de vista."),("Gêneros jornalísticos e informativos","Reconhecer notícia, reportagem, entrevista, fato e opinião."),("Conto, crônica e narrativa","Compreender narrador, personagem, tempo, espaço e enredo."),("Argumentação e opinião","Distinguir tese, argumento, evidência e contra-argumento."),("Classes de palavras no texto","Revisar substantivos, adjetivos, verbos, advérbios e pronomes."),("Sujeito, predicado e concordância","Compreender estrutura da oração e concordância."),("Coesão, coerência e pontuação","Usar conectivos, pontuação e progressão textual."),("Produção textual e reescrita","Planejar, escrever, revisar e melhorar textos.")]},
{"id":"matematica","nome":"Matemática","area":"Matemática","icone":"🧮","cor":"#16a34a","desc":"Números, álgebra, geometria, medidas, estatística e problemas.","lessons":[("Números inteiros e reta numérica","Comparar, ordenar e operar com números positivos e negativos."),("Frações, decimais e equivalência","Relacionar frações, decimais e representações."),("Razão, proporção e escala","Resolver problemas de comparação, mapas e escalas."),("Porcentagem e educação financeira","Calcular descontos, acréscimos e variações percentuais."),("Equações do 1º grau","Representar e resolver situações com incógnitas."),("Ângulos, polígonos e construções","Identificar ângulos, triângulos e quadriláteros."),("Perímetro, área e volume","Calcular medidas em figuras e sólidos simples."),("Estatística, gráficos e probabilidade","Ler tabelas, gráficos, média, moda e mediana.")]},
{"id":"ciencias","nome":"Ciências","area":"Ciências da Natureza","icone":"🔬","cor":"#0f766e","desc":"Matéria, energia, vida, saúde, ecossistemas e sustentabilidade.","lessons":[("Matéria e transformações","Diferenciar substâncias, misturas e fenômenos."),("Máquinas simples e energia","Analisar alavancas, roldanas, força e energia."),("Calor, temperatura e equilíbrio térmico","Compreender transferência de calor e materiais."),("Ecossistemas e relações ecológicas","Entender cadeias alimentares e equilíbrio ecológico."),("Biodiversidade, biomas e conservação","Relacionar biomas brasileiros e impactos ambientais."),("Saúde, saneamento e doenças","Compreender prevenção, vacinação e saneamento."),("Corpo humano e sistemas","Estudar sistemas do corpo de forma integrada."),("Sustentabilidade e consumo responsável","Analisar lixo, água, energia, reciclagem e consumo.")]},
{"id":"historia","nome":"História","area":"Ciências Humanas","icone":"🏛️","cor":"#b45309","desc":"Idade Média, modernidade, navegações, colonização e resistência.","lessons":[("Idade Média e feudalismo","Compreender sociedade feudal, servidão, nobreza e clero."),("Mundo islâmico, comércio e cultura","Estudar expansão islâmica, ciência, comércio e cidades."),("Renascimento comercial e urbano","Analisar cidades, burguesia, comércio e mudanças sociais."),("Estados modernos e absolutismo","Entender centralização política e poder real."),("Grandes navegações e expansão marítima","Relacionar tecnologias, rotas e interesses econômicos."),("Povos indígenas e diversidade nas Américas","Valorizar sociedades indígenas e resistência."),("Colonização portuguesa no Brasil","Estudar engenhos, trabalho e administração colonial."),("Escravidão, resistência e cultura afro-brasileira","Compreender tráfico, quilombos e heranças culturais.")]},
{"id":"geografia","nome":"Geografia","area":"Ciências Humanas","icone":"🗺️","cor":"#7c3aed","desc":"Território, regionalização, população, urbanização, natureza e economia.","lessons":[("Território brasileiro e regionalização","Compreender critérios de regionalização e território."),("Estados, capitais e rede urbana","Localizar UFs, capitais, metrópoles e funções urbanas."),("Grandes Regiões do IBGE","Estudar Norte, Nordeste, Centro-Oeste, Sudeste e Sul."),("Regiões geoeconômicas","Entender Amazônia, Nordeste e Centro-Sul."),("Os 4 Brasis","Compreender a proposta de Milton Santos e Maria Laura Silveira."),("População, migrações e diversidade","Analisar distribuição populacional e migrações."),("Urbanização, industrialização e serviços","Relacionar cidades, indústria, comércio e infraestrutura."),("Natureza, biomas e economia","Relacionar clima, relevo, vegetação e atividades econômicas.")]},
{"id":"ingles","nome":"Língua Inglesa","area":"Linguagens","icone":"🌎","cor":"#dc2626","desc":"Vocabulário, comunicação básica, leitura, rotinas e textos curtos.","lessons":[("Greetings and personal information","Cumprimentos, apresentação pessoal e preferências."),("Verb to be","Usar am, is, are em frases afirmativas, negativas e interrogativas."),("Simple present and routines","Falar sobre hábitos, horários e rotina."),("School, family and daily vocabulary","Ampliar vocabulário de escola, família e atividades."),("Reading strategies","Usar cognatos, contexto, título e palavras-chave."),("There is / There are and places","Descrever lugares, objetos, cidade, escola e casa."),("Can / can't and abilities","Expressar habilidades e permissões."),("Short texts and digital communication","Produzir mensagens e descrições simples.")]},
{"id":"arte","nome":"Arte","area":"Linguagens","icone":"🎨","cor":"#db2777","desc":"Artes visuais, música, dança, teatro, patrimônio e criação.","lessons":[("Elementos das artes visuais","Estudar linha, cor, forma, textura e composição."),("Arte indígena e afro-brasileira","Valorizar matrizes culturais, símbolos e identidade."),("Arte medieval, renascentista e brasileira","Comparar estilos, técnicas e contextos."),("Música, ritmo e cultura popular","Reconhecer gêneros musicais e ritmos."),("Teatro e expressão corporal","Explorar personagem, cena, voz e gesto."),("Dança, corpo e identidade","Relacionar dança, cultura e pertencimento."),("Patrimônio cultural material e imaterial","Compreender memória, festas e preservação."),("Projeto artístico autoral","Planejar, criar e apresentar produção artística.")]},
{"id":"educacao_fisica","nome":"Educação Física","area":"Linguagens","icone":"🏃","cor":"#f59e0b","desc":"Esportes, jogos, ginástica, lutas, dança, saúde e ética.","lessons":[("Capacidades físicas e movimento","Compreender força, resistência e flexibilidade."),("Esportes coletivos e regras","Estudar cooperação, tática e fundamentos."),("Jogos, brincadeiras e cultura corporal","Valorizar jogos populares e cooperativos."),("Ginástica e consciência corporal","Explorar equilíbrio, postura e segurança."),("Lutas, respeito e autocontrole","Compreender ética, disciplina e respeito."),("Danças brasileiras e diversidade cultural","Relacionar ritmos, festas e identidade."),("Saúde, alimentação e atividade física","Discutir sedentarismo, sono e bem-estar."),("Inclusão, cooperação e ética no esporte","Promover participação e respeito às diferenças.")]}
]
SUBJECT_BY_ID={s["id"]:s for s in SUBJECTS}
LESSON_BY_ID={}
for s in SUBJECTS:
    for i,(t,o) in enumerate(s["lessons"],1):
        LESSON_BY_ID[f"{s['id']}_{i}"]={"id":f"{s['id']}_{i}","subject_id":s["id"],"week":i,"title":t,"objective":o}

def db():
    DB_PATH.parent.mkdir(exist_ok=True)
    c=sqlite3.connect(DB_PATH); c.row_factory=sqlite3.Row; return c

def init_db():
    c=db(); cur=c.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, username TEXT UNIQUE, password_hash TEXT, role TEXT, name TEXT, email TEXT, school TEXT, turma TEXT, created_at TEXT, approved INTEGER DEFAULT 1, approved_by INTEGER, approved_at TEXT)")
    cur.execute("CREATE TABLE IF NOT EXISTS attempts(id INTEGER PRIMARY KEY, user_id INTEGER, subject_id TEXT, lesson_id TEXT, kind TEXT, block INTEGER, score REAL, acertos INTEGER, total INTEGER, passed INTEGER, created_at TEXT)")
    cur.execute("CREATE TABLE IF NOT EXISTS lesson_progress(user_id INTEGER, lesson_id TEXT, subject_id TEXT, completed INTEGER, best_score REAL, attempts INTEGER, updated_at TEXT, PRIMARY KEY(user_id,lesson_id))")
    cur.execute("CREATE TABLE IF NOT EXISTS block_progress(user_id INTEGER, subject_id TEXT, block INTEGER, passed INTEGER, best_score REAL, attempts INTEGER, updated_at TEXT, PRIMARY KEY(user_id,subject_id,block))")
    cur.execute("CREATE TABLE IF NOT EXISTS delete_requests(id INTEGER PRIMARY KEY, user_id INTEGER, reason TEXT, status TEXT, created_at TEXT, handled_at TEXT)")
    cols = {row[1] for row in cur.execute("PRAGMA table_info(users)").fetchall()}
    if "approved" not in cols:
        cur.execute("ALTER TABLE users ADD COLUMN approved INTEGER DEFAULT 1")
    if "approved_by" not in cols:
        cur.execute("ALTER TABLE users ADD COLUMN approved_by INTEGER")
    if "approved_at" not in cols:
        cur.execute("ALTER TABLE users ADD COLUMN approved_at TEXT")
    cur.execute("UPDATE users SET approved=1 WHERE approved IS NULL")
    now = datetime.now().isoformat(timespec="seconds")
    if not cur.execute("SELECT id FROM users WHERE username='admin'").fetchone():
        cur.execute("INSERT INTO users(username,password_hash,role,name,email,school,turma,created_at,approved,approved_by,approved_at) VALUES(?,?,?,?,?,?,?,?,?,?,?)",("admin",generate_password_hash("admin123"),"admin","Administrador","","","",now,1,None,now))
    else:
        cur.execute("UPDATE users SET approved=1, approved_at=COALESCE(approved_at, ?) WHERE username='admin'", (now,))
    c.commit(); c.close()
init_db()

def user():
    if "user_id" not in session: return None
    c=db(); u=c.execute("SELECT * FROM users WHERE id=?",(session["user_id"],)).fetchone(); c.close(); return u
def guard():
    u = user()
    if not u: return redirect(url_for("login"))
    if u["role"] != "admin" and not u["approved"]:
        session.clear()
        flash("Seu cadastro ainda está pendente de aprovação por um administrador.")
        return redirect(url_for("login"))
def admin_guard():
    u=user()
    if not u: return redirect(url_for("login"))
    if u["role"]!="admin": abort(403)

def list_users_alpha(search_text=""):
    search_text = (search_text or "").strip()
    c = db()
    if search_text:
        like = f"%{search_text.lower()}%"
        rows = c.execute(
            "SELECT * FROM users WHERE lower(name) LIKE ? OR lower(username) LIKE ? ORDER BY lower(name), lower(username)",
            (like, like)
        ).fetchall()
    else:
        rows = c.execute("SELECT * FROM users ORDER BY lower(name), lower(username)").fetchall()
    c.close()
    return rows

def pending_delete_requests():
    c = db()
    rows = c.execute(
        """SELECT dr.*, u.name, u.username, u.email, u.school, u.turma, u.role
             FROM delete_requests dr
             JOIN users u ON u.id = dr.user_id
             WHERE dr.status='pending'
             ORDER BY lower(u.name), dr.created_at DESC"""
    ).fetchall()
    c.close()
    return rows

def pending_approval_users():
    c = db()
    rows = c.execute(
        "SELECT * FROM users WHERE role!='admin' AND approved=0 ORDER BY lower(name), lower(username)"
    ).fetchall()
    c.close()
    return rows

def delete_user_data(user_id):
    c = db()
    c.execute("DELETE FROM attempts WHERE user_id=?", (user_id,))
    c.execute("DELETE FROM lesson_progress WHERE user_id=?", (user_id,))
    c.execute("DELETE FROM block_progress WHERE user_id=?", (user_id,))
    c.execute("DELETE FROM delete_requests WHERE user_id=?", (user_id,))
    c.execute("DELETE FROM users WHERE id=?", (user_id,))
    c.commit()
    c.close()

def yt(subject, title):
    q1=urllib.parse.quote(f"7º ano {subject} {title} aula")
    q2=urllib.parse.quote(f"7º ano {subject} {title} exercícios")
    return [{"titulo":"YouTube: aula explicativa","url":f"https://www.youtube.com/results?search_query={q1}"},{"titulo":"YouTube: revisão e exercícios","url":f"https://www.youtube.com/results?search_query={q2}"}]

MATERIAL_DIDATICO = {'Leitura e interpretação de textos': [('Introdução ao assunto',
                                        'Interpretar um texto é compreender o que ele diz claramente e também o que ele sugere. O leitor '
                                        'precisa observar tema, informações principais, finalidade, ponto de vista e pistas deixadas pelo '
                                        'autor.'),
                                       ('Tópicos principais',
                                        'Tema, ideia principal, informações explícitas, inferências, finalidade, interlocutor e ponto de '
                                        'vista.'),
                                       ('Desenvolvimento do conteúdo',
                                        'Informação explícita aparece escrita diretamente. Inferência é uma conclusão construída a partir '
                                        'de pistas. A finalidade mostra para que o texto foi produzido: informar, convencer, emocionar, '
                                        'orientar ou divertir.'),
                                       ('Exemplo para entender melhor',
                                        'Se um texto diz que as ruas ficaram alagadas após horas de chuva, a informação explícita é o '
                                        'alagamento; uma inferência possível é que houve dificuldade de circulação.'),
                                       ('Resumo para revisar',
                                        'Leia o texto inteiro, marque palavras importantes, diferencie fato e opinião e confirme se a '
                                        'resposta está apoiada no próprio texto.')],
 'Gêneros jornalísticos e informativos': [('Introdução ao assunto',
                                           'Gêneros jornalísticos são textos produzidos para informar a sociedade sobre acontecimentos e '
                                           'temas de interesse público. Eles circulam em jornais, revistas, sites, televisão, rádio e '
                                           'redes sociais.'),
                                          ('Tópicos principais',
                                           'Notícia, reportagem, entrevista, manchete, lead, fonte, fato, opinião e linguagem objetiva.'),
                                          ('Desenvolvimento do conteúdo',
                                           'A notícia relata um fato recente e responde perguntas como o quê, quem, quando, onde, como e '
                                           'por quê. A reportagem aprofunda o assunto, trazendo dados, entrevistas, imagens e contexto.'),
                                          ('Exemplo para entender melhor',
                                           "A manchete 'Chuvas fortes atingem o Recife' informa um fato. Já a frase 'a situação revela "
                                           "descaso' traz uma avaliação, aproximando-se da opinião."),
                                          ('Resumo para revisar',
                                           'Identifique o fato principal, observe a fonte, diferencie notícia e reportagem e separe '
                                           'informação de opinião.')],
 'Conto, crônica e narrativa': [('Introdução ao assunto',
                                 'Narrativas contam acontecimentos vividos por personagens em determinado tempo e espaço. Contos e '
                                 'crônicas são gêneros narrativos, mas têm extensão, ritmo e objetivos diferentes.'),
                                ('Tópicos principais', 'Narrador, personagem, enredo, conflito, tempo, espaço, clímax e desfecho.'),
                                ('Desenvolvimento do conteúdo',
                                 'O conto costuma ter enredo concentrado, poucos personagens e conflito bem definido. A crônica geralmente '
                                 'parte de situações do cotidiano e pode provocar humor, crítica ou reflexão.'),
                                ('Exemplo para entender melhor',
                                 'Uma crônica sobre uma fila de ônibus pode transformar uma cena comum em reflexão sobre pressa, '
                                 'convivência ou desigualdade.'),
                                ('Resumo para revisar',
                                 'Pergunte: quem narra, quem participa, onde acontece, quando acontece, qual é o conflito e como '
                                 'termina.')],
 'Argumentação e opinião': [('Introdução ao assunto',
                             'Argumentar é defender uma ideia usando justificativas. Em textos de opinião, o autor apresenta uma tese e '
                             'procura convencer o leitor por meio de argumentos.'),
                            ('Tópicos principais',
                             'Tese, argumento, evidência, exemplo, fato, opinião, causa, consequência e contra-argumento.'),
                            ('Desenvolvimento do conteúdo',
                             'Uma tese é a ideia principal defendida. Um argumento explica por que essa ideia faz sentido. Evidências, '
                             'como dados, exemplos e fatos, tornam o argumento mais forte.'),
                            ('Exemplo para entender melhor',
                             'Tese: a leitura deve ser incentivada. Argumento: ler amplia vocabulário e melhora interpretação. Exemplo: '
                             'projetos de biblioteca aumentam contato com livros.'),
                            ('Resumo para revisar',
                             'Localize a tese, confira os argumentos e veja se a conclusão retoma a ideia principal.')],
 'Classes de palavras no texto': [('Introdução ao assunto',
                                   'As classes de palavras ajudam a entender como as frases são construídas e como o sentido é formado no '
                                   'texto.'),
                                  ('Tópicos principais',
                                   'Substantivo, adjetivo, verbo, advérbio, pronome, artigo, numeral, preposição e conjunção.'),
                                  ('Desenvolvimento do conteúdo',
                                   'Cada classe exerce uma função. Substantivos nomeiam; adjetivos caracterizam; verbos indicam ação ou '
                                   'estado; advérbios modificam sentidos; pronomes evitam repetições; conjunções ligam ideias.'),
                                  ('Exemplo para entender melhor',
                                   "Na frase 'A jovem atleta correu rapidamente', 'atleta' é substantivo, 'jovem' é adjetivo, 'correu' é "
                                   "verbo e 'rapidamente' é advérbio."),
                                  ('Resumo para revisar', 'Observe a palavra no contexto e pergunte qual função ela exerce na frase.')],
 'Sujeito, predicado e concordância': [('Introdução ao assunto',
                                        'A oração geralmente apresenta sujeito e predicado. O sujeito indica de quem ou do que se fala; o '
                                        'predicado informa algo sobre esse sujeito.'),
                                       ('Tópicos principais',
                                        'Sujeito simples, composto, oculto, predicado, concordância verbal e concordância nominal.'),
                                       ('Desenvolvimento do conteúdo',
                                        'Concordância verbal ocorre quando o verbo se ajusta ao sujeito. Concordância nominal ocorre '
                                        'quando artigos, adjetivos e numerais concordam com o substantivo em gênero e número.'),
                                       ('Exemplo para entender melhor',
                                        "Em 'Os alunos estudaram', o sujeito é 'Os alunos' e o verbo está no plural para concordar com "
                                        'ele.'),
                                       ('Resumo para revisar',
                                        'Encontre o verbo, identifique o sujeito e confira se nomes e verbos concordam corretamente.')],
 'Coesão, coerência e pontuação': [('Introdução ao assunto',
                                    'Um texto precisa de ligação entre as partes e sentido geral. Coesão é a conexão entre palavras e '
                                    'frases; coerência é a lógica das ideias.'),
                                   ('Tópicos principais',
                                    'Conectivos, pronomes, progressão textual, repetição, vírgula, ponto final, dois-pontos, travessão e '
                                    'interrogação.'),
                                   ('Desenvolvimento do conteúdo',
                                    "Conectivos como 'mas', 'porque', 'portanto' e 'além disso' mostram relações entre ideias. A pontuação "
                                    'organiza pausas, sentidos e intenções.'),
                                   ('Exemplo para entender melhor',
                                    "A frase 'Vamos comer, crianças' é muito diferente de 'Vamos comer crianças'. A vírgula altera "
                                    'completamente o sentido.'),
                                   ('Resumo para revisar',
                                    'Verifique se as ideias estão em ordem, se os conectivos fazem sentido e se a pontuação orienta a '
                                    'leitura.')],
 'Produção textual e reescrita': [('Introdução ao assunto',
                                   'Produzir texto é planejar, escrever, revisar e melhorar. A qualidade do texto depende de objetivo, '
                                   'leitor, gênero e organização das ideias.'),
                                  ('Tópicos principais',
                                   'Planejamento, introdução, desenvolvimento, conclusão, parágrafo, revisão, reescrita e adequação ao '
                                   'gênero.'),
                                  ('Desenvolvimento do conteúdo',
                                   'A reescrita permite melhorar clareza, pontuação, argumentos, ortografia e ligação entre ideias. Um bom '
                                   'texto raramente nasce pronto na primeira versão.'),
                                  ('Exemplo para entender melhor',
                                   'Para escrever sobre uso do celular na escola, o aluno pode apresentar o tema, defender uma posição, '
                                   'usar exemplos e concluir retomando a ideia principal.'),
                                  ('Resumo para revisar',
                                   'Confira se respondeu ao tema, se há começo, meio e fim, e se a linguagem combina com o gênero '
                                   'pedido.')],
 'Números inteiros e reta numérica': [('Introdução ao assunto',
                                       'Números inteiros incluem positivos, negativos e zero. Eles aparecem em temperatura, saldo '
                                       'bancário, altitude, andares e pontuações.'),
                                      ('Tópicos principais',
                                       'Reta numérica, comparação, ordem, módulo, oposto, adição e subtração com sinais.'),
                                      ('Desenvolvimento do conteúdo',
                                       'Na reta numérica, os valores aumentam para a direita e diminuem para a esquerda. O oposto de +5 é '
                                       '-5. O módulo representa distância até o zero.'),
                                      ('Exemplo para entender melhor',
                                       'Se a temperatura estava em -2°C e subiu 5°C, chegou a 3°C: -2 + 5 = 3.'),
                                      ('Resumo para revisar',
                                       'Desenhe a reta, observe o sentido do deslocamento e compare a posição dos números.')],
 'Frações, decimais e equivalência': [('Introdução ao assunto',
                                       'Frações representam partes de um todo ou comparações entre quantidades. Decimais são outra forma '
                                       'de representar partes, como décimos e centésimos.'),
                                      ('Tópicos principais',
                                       'Numerador, denominador, frações equivalentes, simplificação, comparação, decimal e reta numérica.'),
                                      ('Desenvolvimento do conteúdo',
                                       'Frações equivalentes têm o mesmo valor, embora usem números diferentes. 1/2, 2/4 e 0,5 representam '
                                       'a mesma quantidade.'),
                                      ('Exemplo para entender melhor',
                                       'Se uma pizza tem 8 pedaços e 4 foram comidos, a fração comida é 4/8, equivalente a 1/2.'),
                                      ('Resumo para revisar',
                                       'Identifique o todo, veja em quantas partes foi dividido e simplifique quando possível.')],
 'Razão, proporção e escala': [('Introdução ao assunto',
                                'Razão compara duas grandezas. Proporção é a igualdade entre razões. Escala relaciona medidas de desenho, '
                                'mapa ou planta com medidas reais.'),
                               ('Tópicos principais', 'Razão, proporção, regra de três, escala numérica, escala gráfica, mapas e plantas.'),
                               ('Desenvolvimento do conteúdo',
                                'Quando duas grandezas variam proporcionalmente, é possível encontrar valores desconhecidos mantendo a '
                                'mesma relação. Em mapas, escala 1:100.000 significa que 1 cm representa 100.000 cm reais.'),
                               ('Exemplo para entender melhor',
                                'Se 2 cadernos custam R$ 10, 4 cadernos custam R$ 20, mantendo a proporção.'),
                               ('Resumo para revisar',
                                'Identifique as grandezas, mantenha unidades compatíveis e verifique se há proporcionalidade.')],
 'Porcentagem e educação financeira': [('Introdução ao assunto',
                                        'Porcentagem representa partes de 100 e aparece em descontos, juros, pesquisas, notas, promoções e '
                                        'planejamento financeiro.'),
                                       ('Tópicos principais',
                                        'Percentual, fração, decimal, desconto, acréscimo, juros simples, consumo consciente e comparação '
                                        'de preços.'),
                                       ('Desenvolvimento do conteúdo',
                                        '20% significa 20 em cada 100, ou 0,20. Em finanças, porcentagem ajuda a avaliar preços, '
                                        'economias, aumentos e dívidas.'),
                                       ('Exemplo para entender melhor',
                                        'Um produto de R$ 200 com 10% de desconto fica R$ 20 mais barato, custando R$ 180.'),
                                       ('Resumo para revisar',
                                        'Calcule primeiro o valor percentual e depois some ou subtraia conforme o problema.')],
 'Equações do 1º grau': [('Introdução ao assunto',
                          'Equações do 1º grau são igualdades com uma incógnita. Resolver é descobrir o valor que torna a sentença '
                          'verdadeira.'),
                         ('Tópicos principais', 'Incógnita, igualdade, membros, operações inversas, isolamento do x e verificação.'),
                         ('Desenvolvimento do conteúdo',
                          'A equação funciona como uma balança: o que se faz de um lado também deve ser feito do outro. Usamos operações '
                          'inversas para isolar a incógnita.'),
                         ('Exemplo para entender melhor', 'Em x + 7 = 15, subtraímos 7 dos dois lados e encontramos x = 8.'),
                         ('Resumo para revisar', 'Isole a incógnita, calcule com atenção e substitua o resultado para conferir.')],
 'Ângulos, polígonos e construções': [('Introdução ao assunto',
                                       'Geometria estuda formas, medidas e relações espaciais. Ângulos e polígonos aparecem em objetos, '
                                       'construções, pisos, mapas e desenhos.'),
                                      ('Tópicos principais',
                                       'Ângulo reto, agudo, obtuso, triângulos, quadriláteros, polígonos, vértices, lados e diagonais.'),
                                      ('Desenvolvimento do conteúdo',
                                       'Polígono é uma figura plana fechada formada por segmentos de reta. Ângulos indicam a abertura '
                                       'entre semirretas e são medidos em graus.'),
                                      ('Exemplo para entender melhor',
                                       'Uma porta aberta forma um ângulo com a parede; um campo de futebol pode ser representado por um '
                                       'retângulo.'),
                                      ('Resumo para revisar',
                                       'Conte lados e vértices, observe ângulos e use régua ou transferidor quando necessário.')],
 'Perímetro, área e volume': [('Introdução ao assunto',
                               'Perímetro, área e volume são medidas usadas para descrever figuras e objetos. Perímetro mede contorno; '
                               'área mede superfície; volume mede espaço ocupado.'),
                              ('Tópicos principais',
                               'Unidades de medida, perímetro, área de figuras planas, volume de sólidos e conversões.'),
                              ('Desenvolvimento do conteúdo',
                               'Para calcular perímetro, somamos os lados. Para área, usamos fórmulas conforme a figura. Para volume de '
                               'bloco retangular, multiplicamos comprimento, largura e altura.'),
                              ('Exemplo para entender melhor', 'Um terreno de 10 m por 5 m tem perímetro 30 m e área 50 m².'),
                              ('Resumo para revisar',
                               'Observe se o problema pede contorno, superfície ou espaço interno e use a unidade correta.')],
 'Estatística, gráficos e probabilidade': [('Introdução ao assunto',
                                            'Estatística organiza e interpreta dados. Probabilidade estuda chances de ocorrência de '
                                            'eventos.'),
                                           ('Tópicos principais',
                                            'Tabelas, gráficos, média, mediana, moda, frequência, chance, evento e casos possíveis.'),
                                           ('Desenvolvimento do conteúdo',
                                            'Média é a soma dos valores dividida pela quantidade. Moda é o valor que mais aparece. Mediana '
                                            'é o valor central com os dados em ordem.'),
                                           ('Exemplo para entender melhor',
                                            'Nas notas 6, 7 e 8, a média é 7. Em uma moeda, a chance de sair cara é 1 em 2.'),
                                           ('Resumo para revisar',
                                            'Leia título, legenda e escala do gráfico; organize dados antes de calcular.')],
 'Matéria e transformações': [('Introdução ao assunto',
                               'Matéria é tudo que tem massa e ocupa espaço. Ela forma objetos, água, ar, alimentos, seres vivos e '
                               'materiais do cotidiano.'),
                              ('Tópicos principais',
                               'Substâncias, misturas, propriedades, estados físicos, transformação física e transformação química.'),
                              ('Desenvolvimento do conteúdo',
                               'Transformação física muda forma ou estado, mas não cria nova substância. Transformação química forma novas '
                               'substâncias, como na queima ou ferrugem.'),
                              ('Exemplo para entender melhor',
                               'Gelo derretendo continua sendo água, portanto é transformação física. Papel queimando forma novas '
                               'substâncias, sendo transformação química.'),
                              ('Resumo para revisar', 'Pergunte se surgiu nova substância para diferenciar fenômeno físico e químico.')],
 'Máquinas simples e formas de energia': [('Introdução ao assunto',
                                           'Máquinas simples facilitam tarefas como levantar, cortar, puxar ou mover objetos. Elas ajudam '
                                           'a usar força de modo mais eficiente.'),
                                          ('Tópicos principais',
                                           'Alavanca, roldana, plano inclinado, roda e eixo, força, trabalho e transformação de energia.'),
                                          ('Desenvolvimento do conteúdo',
                                           'Alavancas ampliam ou direcionam força; roldanas ajudam a levantar; planos inclinados reduzem '
                                           'esforço em subidas. Em todos os casos, há uso de energia.'),
                                          ('Exemplo para entender melhor',
                                           'Uma rampa permite subir uma caixa com menos força do que levantá-la verticalmente.'),
                                          ('Resumo para revisar',
                                           'Identifique a máquina simples, a força aplicada e a transformação de energia envolvida.')],
 'Calor, temperatura e equilíbrio térmico': [('Introdução ao assunto',
                                              'Temperatura mede o grau de agitação das partículas. Calor é energia térmica em '
                                              'transferência de um corpo mais quente para outro mais frio.'),
                                             ('Tópicos principais',
                                              'Calor, temperatura, condução, convecção, irradiação, equilíbrio térmico, isolantes e '
                                              'condutores.'),
                                             ('Desenvolvimento do conteúdo',
                                              'Quando corpos com temperaturas diferentes entram em contato, trocam calor até o equilíbrio '
                                              'térmico. Metais conduzem calor bem; madeira e plástico conduzem menos.'),
                                             ('Exemplo para entender melhor',
                                              'Uma colher de metal esquenta em uma panela por condução; o ar quente subindo é convecção.'),
                                             ('Resumo para revisar',
                                              'Não confunda calor com temperatura: calor é transferência de energia; temperatura é '
                                              'medida.')],
 'Ecossistemas e relações ecológicas': [('Introdução ao assunto',
                                         'Ecossistema é o conjunto de seres vivos e componentes não vivos de um ambiente, como água, luz, '
                                         'solo e temperatura.'),
                                        ('Tópicos principais',
                                         'Produtores, consumidores, decompositores, cadeia alimentar, teia alimentar, habitat, nicho e '
                                         'equilíbrio.'),
                                        ('Desenvolvimento do conteúdo',
                                         'Produtores fabricam alimento; consumidores se alimentam de outros seres; decompositores reciclam '
                                         'matéria orgânica. Essas relações mantêm o fluxo de energia.'),
                                        ('Exemplo para entender melhor',
                                         'Capim, gafanhoto, sapo e cobra podem formar uma cadeia alimentar simples.'),
                                        ('Resumo para revisar', 'Identifique quem produz, quem consome e quem decompõe.')],
 'Biodiversidade, biomas e conservação': [('Introdução ao assunto',
                                           'Biodiversidade é a variedade de seres vivos, ambientes e relações ecológicas. O Brasil possui '
                                           'grande diversidade de biomas.'),
                                          ('Tópicos principais',
                                           'Amazônia, Cerrado, Caatinga, Mata Atlântica, Pantanal, Pampa, conservação e impactos '
                                           'ambientais.'),
                                          ('Desenvolvimento do conteúdo',
                                           'Cada bioma tem clima, vegetação, fauna e formas de ocupação próprias. A perda de '
                                           'biodiversidade afeta água, solo, clima e cadeias alimentares.'),
                                          ('Exemplo para entender melhor',
                                           'O desmatamento da Mata Atlântica reduz habitat, aumenta erosão e ameaça nascentes.'),
                                          ('Resumo para revisar',
                                           'Associe cada bioma às suas características e aos principais impactos humanos.')],
 'Saúde, saneamento e doenças': [('Introdução ao assunto',
                                  'Saúde envolve bem-estar físico, mental e social. Saneamento básico é essencial para prevenir doenças e '
                                  'melhorar a qualidade de vida.'),
                                 ('Tópicos principais',
                                  'Água tratada, esgoto, lixo, drenagem, higiene, vacinação, vetores e doenças transmissíveis.'),
                                 ('Desenvolvimento do conteúdo',
                                  'Sem saneamento, aumentam riscos de diarreia, verminoses, leptospirose e dengue. Vacinação e higiene '
                                  'também reduzem transmissão de doenças.'),
                                 ('Exemplo para entender melhor', 'Água parada favorece o mosquito Aedes aegypti, transmissor da dengue.'),
                                 ('Resumo para revisar', 'Relacione doença, forma de transmissão, prevenção e condições de saneamento.')],
 'Corpo humano e integração dos sistemas': [('Introdução ao assunto',
                                             'O corpo humano funciona pela integração de sistemas. Digestão, respiração, circulação, '
                                             'movimento e controle nervoso atuam juntos.'),
                                            ('Tópicos principais',
                                             'Sistemas digestório, respiratório, circulatório, locomotor e nervoso; nutrientes, oxigênio e '
                                             'energia.'),
                                            ('Desenvolvimento do conteúdo',
                                             'O digestório transforma alimentos em nutrientes; o respiratório capta oxigênio; o '
                                             'circulatório transporta substâncias; o locomotor permite movimento; o nervoso coordena '
                                             'ações.'),
                                            ('Exemplo para entender melhor',
                                             'Durante uma corrida, respiração e batimentos aumentam para levar oxigênio e energia aos '
                                             'músculos.'),
                                            ('Resumo para revisar', 'Estude os sistemas conectados, não como partes isoladas.')],
 'Sustentabilidade e consumo responsável': [('Introdução ao assunto',
                                             'Sustentabilidade é usar recursos naturais com responsabilidade, pensando no presente e nas '
                                             'próximas gerações.'),
                                            ('Tópicos principais',
                                             'Consumo consciente, reciclagem, reutilização, redução de lixo, água, energia e impactos '
                                             'ambientais.'),
                                            ('Desenvolvimento do conteúdo',
                                             'Consumir de modo responsável envolve evitar desperdício, escolher melhor, reutilizar '
                                             'materiais e reduzir resíduos. Ações individuais e políticas públicas se complementam.'),
                                            ('Exemplo para entender melhor',
                                             'Usar garrafa reutilizável, separar resíduos e economizar energia são práticas sustentáveis.'),
                                            ('Resumo para revisar', 'Relacione hábitos cotidianos aos impactos ambientais e sociais.')],
 'Idade Média e feudalismo': [('Introdução ao assunto',
                               'A Idade Média europeia foi marcada pela vida rural, pelo poder da terra e pela influência da Igreja.'),
                              ('Tópicos principais', 'Feudo, clero, nobreza, servos, suserania, vassalagem e economia agrária.'),
                              ('Desenvolvimento do conteúdo',
                               'O feudalismo organizava a sociedade em grupos hierarquizados. Senhores controlavam terras; servos '
                               'trabalhavam e pagavam obrigações; o clero orientava a vida religiosa e cultural.'),
                              ('Exemplo para entender melhor', 'Um feudo reunia campos, moradias, igreja, moinho e áreas de produção.'),
                              ('Resumo para revisar',
                               'Revise quem trabalhava, quem possuía terras, quem protegia e quem exercia influência religiosa.')],
 'Mundo islâmico, comércio e cultura': [('Introdução ao assunto',
                                         'O mundo islâmico surgiu no século VII e se expandiu por várias regiões, formando redes '
                                         'comerciais e culturais.'),
                                        ('Tópicos principais',
                                         'Islamismo, Maomé, Alcorão, expansão, cidades, comércio, ciência e trocas culturais.'),
                                        ('Desenvolvimento do conteúdo',
                                         'Cidades islâmicas conectavam rotas entre Oriente e Ocidente. Estudiosos desenvolveram '
                                         'matemática, medicina, astronomia e traduções de textos antigos.'),
                                        ('Exemplo para entender melhor', 'Bagdá e Córdoba foram importantes centros urbanos e culturais.'),
                                        ('Resumo para revisar', 'Relacione religião, comércio, cidades e conhecimento.')],
 'Renascimento comercial e urbano': [('Introdução ao assunto',
                                      'Na Baixa Idade Média, o comércio cresceu e as cidades ganharam importância.'),
                                     ('Tópicos principais', 'Burgos, burguesia, feiras, moeda, bancos, rotas e corporações de ofício.'),
                                     ('Desenvolvimento do conteúdo',
                                      'O crescimento das trocas comerciais fortaleceu artesãos, comerciantes e banqueiros, modificando a '
                                      'economia rural feudal.'),
                                     ('Exemplo para entender melhor', 'Feiras medievais reuniam mercadores de várias regiões.'),
                                     ('Resumo para revisar', 'Revise como comércio e cidades transformaram a sociedade medieval.')],
 'Estados modernos e absolutismo': [('Introdução ao assunto',
                                     'Estados modernos surgiram com a centralização do poder nas monarquias europeias.'),
                                    ('Tópicos principais', 'Monarquia, absolutismo, impostos, exército, burocracia e mercantilismo.'),
                                    ('Desenvolvimento do conteúdo',
                                     'Reis fortaleceram administrações, cobraram impostos, criaram exércitos e reduziram poderes locais da '
                                     'nobreza.'),
                                    ('Exemplo para entender melhor', 'Luís XIV simboliza o poder real concentrado.'),
                                    ('Resumo para revisar', 'Relacione absolutismo à centralização política.')],
 'Grandes navegações e expansão marítima': [('Introdução ao assunto',
                                             'As navegações dos séculos XV e XVI ampliaram contatos entre continentes e rotas comerciais.'),
                                            ('Tópicos principais',
                                             'Caravelas, bússola, astrolábio, especiarias, Portugal, Espanha e colonização.'),
                                            ('Desenvolvimento do conteúdo',
                                             'Europeus buscavam novas rotas comerciais. As viagens geraram trocas, exploração, conflitos e '
                                             'colonização.'),
                                            ('Exemplo para entender melhor', 'A chegada portuguesa às Américas integra esse processo.'),
                                            ('Resumo para revisar', 'Revise interesses econômicos, tecnologias e consequências.')],
 'Povos indígenas e diversidade nas Américas': [('Introdução ao assunto',
                                                 'Antes dos europeus, as Américas eram habitadas por povos indígenas muito diversos.'),
                                                ('Tópicos principais',
                                                 'Território, cultura, agricultura, caça, pesca, aldeias, impérios, resistência e '
                                                 'memória.'),
                                                ('Desenvolvimento do conteúdo',
                                                 'Havia sociedades nômades, agrícolas e grandes impérios. Cada povo possuía línguas, '
                                                 'crenças e formas próprias de organização.'),
                                                ('Exemplo para entender melhor',
                                                 'Astecas, incas, tupis e guaranis mostram essa diversidade.'),
                                                ('Resumo para revisar', 'Fale em povos indígenas no plural e evite generalizações.')],
 'Colonização portuguesa no Brasil': [('Introdução ao assunto',
                                       'A colonização portuguesa envolveu exploração econômica, ocupação territorial e conflitos.'),
                                      ('Tópicos principais',
                                       'Pau-brasil, capitanias, governo-geral, engenho, açúcar, plantation e trabalho escravizado.'),
                                      ('Desenvolvimento do conteúdo',
                                       'Portugal organizou a colônia para gerar riqueza, especialmente com a produção açucareira no '
                                       'Nordeste.'),
                                      ('Exemplo para entender melhor',
                                       'O engenho reunia canaviais, casa-grande, senzala, capela e moenda.'),
                                      ('Resumo para revisar', 'Relacione colonização a economia, poder e trabalho.')],
 'Escravidão, resistência e cultura afro-brasileira': [('Introdução ao assunto',
                                                        'A escravidão africana marcou profundamente a formação histórica do Brasil.'),
                                                       ('Tópicos principais',
                                                        'Tráfico atlântico, trabalho escravizado, senzala, resistência, quilombos e '
                                                        'cultura afro-brasileira.'),
                                                       ('Desenvolvimento do conteúdo',
                                                        'Pessoas escravizadas resistiram por fugas, quilombos, revoltas, preservação '
                                                        'cultural e redes de solidariedade.'),
                                                       ('Exemplo para entender melhor',
                                                        'O Quilombo dos Palmares é exemplo de resistência coletiva.'),
                                                       ('Resumo para revisar', 'Estude violência, resistência e heranças culturais.')],
 'Território brasileiro e regionalização': [('Introdução ao assunto',
                                             'Território é uma área organizada por uma sociedade. O território brasileiro é diverso e '
                                             'extenso.'),
                                            ('Tópicos principais',
                                             'Território, região, regionalização, IBGE, regiões geoeconômicas e 4 Brasis.'),
                                            ('Desenvolvimento do conteúdo',
                                             'Regionalizar é dividir o espaço por critérios naturais, econômicos, políticos ou culturais '
                                             'para compreender diferenças.'),
                                            ('Exemplo para entender melhor', 'O IBGE divide o Brasil em cinco Grandes Regiões.'),
                                            ('Resumo para revisar', 'Compare os critérios de cada regionalização.')],
 'Estados, capitais e rede urbana': [('Introdução ao assunto',
                                      'O Brasil tem 26 estados e o Distrito Federal. Capitais concentram funções administrativas e '
                                      'serviços.'),
                                     ('Tópicos principais', 'Estado, capital, município, metrópole, rede urbana e fluxos.'),
                                     ('Desenvolvimento do conteúdo',
                                      'As cidades se conectam por transportes, comércio, saúde, educação e informação. Algumas influenciam '
                                      'áreas muito maiores.'),
                                     ('Exemplo para entender melhor',
                                      'São Paulo, Brasília, Recife, Manaus e Salvador exercem papéis urbanos importantes.'),
                                     ('Resumo para revisar', 'Revise capitais e funções das cidades.')],
 'Grandes Regiões do IBGE': [('Introdução ao assunto', 'As Grandes Regiões do IBGE são Norte, Nordeste, Centro-Oeste, Sudeste e Sul.'),
                             ('Tópicos principais', 'Estados, localização, características naturais, economia, população e desigualdades.'),
                             ('Desenvolvimento do conteúdo',
                              'Essa divisão organiza dados estatísticos e políticas públicas, facilitando comparações regionais.'),
                             ('Exemplo para entender melhor',
                              'O Norte tem grande extensão amazônica; o Sudeste é muito urbanizado e industrializado.'),
                             ('Resumo para revisar', 'Conheça estados e características gerais sem criar estereótipos.')],
 'Regiões geoeconômicas': [('Introdução ao assunto', 'As regiões geoeconômicas dividem o Brasil em Amazônia, Nordeste e Centro-Sul.'),
                           ('Tópicos principais', 'Formação histórica, economia, ocupação, industrialização e fronteiras econômicas.'),
                           ('Desenvolvimento do conteúdo',
                            'Essa proposta não segue exatamente limites estaduais; ela destaca dinâmicas econômicas e históricas.'),
                           ('Exemplo para entender melhor', 'O Centro-Sul concentra maior dinamismo urbano-industrial.'),
                           ('Resumo para revisar', 'Compare com a divisão oficial do IBGE.')],
 'Os 4 Brasis': [('Introdução ao assunto', 'Os 4 Brasis analisam a distribuição desigual de técnica, ciência, informação e redes.'),
                 ('Tópicos principais', 'Região Concentrada, Centro-Oeste, Nordeste, Amazônica e meio técnico-científico-informacional.'),
                 ('Desenvolvimento do conteúdo',
                  'A proposta mostra que infraestrutura, tecnologia, serviços e redes não se distribuem igualmente pelo território.'),
                 ('Exemplo para entender melhor', 'A Região Concentrada tem maior densidade de redes e atividades modernas.'),
                 ('Resumo para revisar', 'Associe a proposta à modernização desigual.')],
 'População, migrações e diversidade': [('Introdução ao assunto',
                                         'A população brasileira é diversa e distribuída de forma desigual pelo território.'),
                                        ('Tópicos principais',
                                         'Densidade demográfica, migração, êxodo rural, imigração, diversidade e desigualdade.'),
                                        ('Desenvolvimento do conteúdo',
                                         'Migrações ocorrem por trabalho, estudo, família, clima, conflitos ou busca por melhores '
                                         'condições de vida.'),
                                        ('Exemplo para entender melhor', 'O crescimento de São Paulo recebeu migrantes de várias regiões.'),
                                        ('Resumo para revisar', 'Relacione migração a causas econômicas, sociais e culturais.')],
 'Urbanização, industrialização e serviços': [('Introdução ao assunto',
                                               'Urbanização é o crescimento das cidades; industrialização é a expansão da produção '
                                               'industrial.'),
                                              ('Tópicos principais',
                                               'Metrópole, periferia, indústria, setor terciário, mobilidade, infraestrutura e '
                                               'desigualdade urbana.'),
                                              ('Desenvolvimento do conteúdo',
                                               'A industrialização atraiu trabalhadores e fortaleceu cidades. O setor de serviços '
                                               'tornou-se central na vida urbana.'),
                                              ('Exemplo para entender melhor',
                                               'Capitais oferecem hospitais, universidades, bancos e serviços especializados.'),
                                              ('Resumo para revisar', 'Entenda a relação entre indústria, serviços e cidades.')],
 'Natureza, biomas e economia': [('Introdução ao assunto',
                                  'A diversidade natural do Brasil influencia atividades econômicas e formas de ocupação.'),
                                 ('Tópicos principais',
                                  'Biomas, clima, relevo, rios, recursos naturais, agropecuária, mineração e impactos ambientais.'),
                                 ('Desenvolvimento do conteúdo',
                                  'A economia utiliza recursos naturais, mas pode gerar desmatamento, poluição e perda de biodiversidade.'),
                                 ('Exemplo para entender melhor',
                                  'No Cerrado, expansão agropecuária aumenta produção e pressiona vegetação e água.'),
                                 ('Resumo para revisar', 'Relacione biomas, economia e conservação.')],
 'Greetings and personal information': [('Introdução ao assunto',
                                         'Cumprimentos e informações pessoais são a base da comunicação inicial em inglês.'),
                                        ('Tópicos principais', 'Hello, hi, good morning, my name is, I am, I am from, I like.'),
                                        ('Desenvolvimento do conteúdo',
                                         'O aluno aprende a dizer nome, idade, origem, escola e preferências usando frases curtas.'),
                                        ('Exemplo para entender melhor', 'My name is Ana. I am from Brazil. I like music.'),
                                        ('Resumo para revisar', 'Pratique frases sobre você.')],
 'Verb to be': [('Introdução ao assunto', 'O verbo to be significa ser ou estar, dependendo do contexto.'),
                ('Tópicos principais', 'Am, is, are, formas afirmativa, negativa e interrogativa.'),
                ('Desenvolvimento do conteúdo', 'Usamos am com I, is com he/she/it e are com you/we/they.'),
                ('Exemplo para entender melhor', 'She is my friend. They are at school. Are you ready?'),
                ('Resumo para revisar', 'Associe cada pronome à forma correta.')],
 'Simple present and routines': [('Introdução ao assunto', 'O simple present fala de hábitos, rotinas, fatos gerais e preferências.'),
                                 ('Tópicos principais', "Do, does, don't, doesn't, terceira pessoa e advérbios de frequência."),
                                 ('Desenvolvimento do conteúdo',
                                  'Com he/she/it, muitos verbos recebem -s ou -es. Perguntas usam do ou does.'),
                                 ('Exemplo para entender melhor', 'She plays soccer. Do you study every day?'),
                                 ('Resumo para revisar', 'Observe o sujeito antes de escolher a forma verbal.')],
 'School, family and daily vocabulary': [('Introdução ao assunto',
                                          'Vocabulário de escola, família e rotina permite compreender textos simples.'),
                                         ('Tópicos principais', 'School, teacher, student, father, mother, homework, breakfast, lunch.'),
                                         ('Desenvolvimento do conteúdo',
                                          'Palavras devem ser aprendidas em frases, não apenas em listas isoladas.'),
                                         ('Exemplo para entender melhor', 'My mother is a teacher. I do my homework after school.'),
                                         ('Resumo para revisar', 'Organize palavras por tema e crie frases.')],
 'Reading strategies': [('Introdução ao assunto', 'Estratégias de leitura ajudam a entender textos em inglês sem traduzir tudo.'),
                        ('Tópicos principais', 'Cognatos, título, imagens, contexto, palavras-chave e ideia geral.'),
                        ('Desenvolvimento do conteúdo', 'Cognatos e pistas visuais ajudam a prever o assunto e compreender a mensagem.'),
                        ('Exemplo para entender melhor', 'Healthy Food com imagem de frutas indica texto sobre alimentação saudável.'),
                        ('Resumo para revisar', 'Busque a ideia geral antes de traduzir detalhes.')],
 'There is / There are and places': [('Introdução ao assunto', 'There is e there are indicam existência.'),
                                     ('Tópicos principais', 'Singular, plural, lugares, objetos e preposições de lugar.'),
                                     ('Desenvolvimento do conteúdo',
                                      'There is é usado no singular; there are, no plural. Preposições localizam objetos.'),
                                     ('Exemplo para entender melhor', 'There is a book on the table. There are students in the classroom.'),
                                     ('Resumo para revisar', 'Veja se o substantivo está no singular ou plural.')],
 "Can / can't and abilities": [('Introdução ao assunto', "Can e can't expressam habilidades, possibilidades e permissões."),
                               ('Tópicos principais', 'Abilities, affirmative, negative, questions and short answers.'),
                               ('Desenvolvimento do conteúdo', "Depois de can ou can't, o verbo principal fica na forma base."),
                               ('Exemplo para entender melhor', "I can swim. She can't drive. Can you dance?"),
                               ('Resumo para revisar', 'Pratique frases sobre o que consegue fazer.')],
 'Short texts and digital communication': [('Introdução ao assunto',
                                            'Textos curtos em inglês aparecem em perfis, mensagens e e-mails simples.'),
                                           ('Tópicos principais', 'Profile, message, email, likes, greetings and closing.'),
                                           ('Desenvolvimento do conteúdo',
                                            'Esses textos são objetivos e usam frases curtas para comunicar informações básicas.'),
                                           ('Exemplo para entender melhor', 'Hi, João! I am at school now. See you later!'),
                                           ('Resumo para revisar', 'Escreva mensagens simples e adequadas ao contexto.')],
 'Elementos das artes visuais': [('Introdução ao assunto',
                                  'Artes visuais usam elementos como linha, cor, forma e textura para criar sentidos.'),
                                 ('Tópicos principais', 'Ponto, linha, forma, cor, textura, volume, perspectiva e composição.'),
                                 ('Desenvolvimento do conteúdo',
                                  'A organização dos elementos visuais produz sensações, emoções e interpretações.'),
                                 ('Exemplo para entender melhor', 'Cores escuras e linhas diagonais podem sugerir tensão.'),
                                 ('Resumo para revisar', 'Observe o que aparece e como foi organizado.')],
 'Arte indígena e afro-brasileira': [('Introdução ao assunto',
                                      'A arte indígena e afro-brasileira expressa memória, identidade, espiritualidade e resistência.'),
                                     ('Tópicos principais',
                                      'Grafismos, cerâmica, pintura corporal, música, dança, ancestralidade e símbolos.'),
                                     ('Desenvolvimento do conteúdo',
                                      'Essas produções possuem significados sociais e culturais, não são apenas decoração.'),
                                     ('Exemplo para entender melhor',
                                      'Grafismos indígenas podem indicar pertencimento e relação com a natureza.'),
                                     ('Resumo para revisar', 'Valorize diversidade e evite generalizações.')],
 'Arte medieval, renascentista e brasileira': [('Introdução ao assunto',
                                                'A história da arte mostra mudanças nas formas de representar o mundo.'),
                                               ('Tópicos principais',
                                                'Arte sacra medieval, perspectiva, humanismo, temas religiosos e arte brasileira.'),
                                               ('Desenvolvimento do conteúdo',
                                                'A arte medieval valorizou temas religiosos; o Renascimento destacou proporção e figura '
                                                'humana.'),
                                               ('Exemplo para entender melhor',
                                                'Vitrais medievais ensinavam histórias religiosas; pinturas renascentistas usavam '
                                                'profundidade.'),
                                               ('Resumo para revisar', 'Relacione estilo artístico e contexto histórico.')],
 'Música, ritmo e cultura popular': [('Introdução ao assunto', 'Música combina sons, pausas, ritmo, melodia e timbre.'),
                                     ('Tópicos principais', 'Ritmo, melodia, timbre, instrumentos, gêneros musicais e cultura popular.'),
                                     ('Desenvolvimento do conteúdo',
                                      'Ritmos populares expressam festas, tradições e identidades regionais.'),
                                     ('Exemplo para entender melhor',
                                      'Frevo, maracatu, samba, forró e carimbó têm histórias e contextos próprios.'),
                                     ('Resumo para revisar', 'Escute exemplos e identifique ritmo e instrumentos.')],
 'Teatro e expressão corporal': [('Introdução ao assunto', 'Teatro usa corpo, voz, espaço e personagem para representar ações e ideias.'),
                                 ('Tópicos principais', 'Personagem, cena, improvisação, roteiro, gesto, voz e espaço cênico.'),
                                 ('Desenvolvimento do conteúdo',
                                  'O corpo e a voz comunicam emoções, intenções e relações entre personagens.'),
                                 ('Exemplo para entender melhor', 'Uma cena de feira pode criar vendedores, compradores e conflitos.'),
                                 ('Resumo para revisar', 'Observe personagem, ação e intenção expressiva.')],
 'Dança, corpo e identidade': [('Introdução ao assunto', 'Dança é expressão corporal organizada por ritmo, espaço e cultura.'),
                               ('Tópicos principais', 'Movimento, coreografia, ritmo, identidade, danças populares e diversidade.'),
                               ('Desenvolvimento do conteúdo', 'Cada dança tem origem, significado e relação com grupos sociais.'),
                               ('Exemplo para entender melhor', 'Frevo, quadrilha e samba de roda expressam culturas brasileiras.'),
                               ('Resumo para revisar', 'Relacione dança ao contexto cultural.')],
 'Patrimônio cultural material e imaterial': [('Introdução ao assunto',
                                               'Patrimônio cultural reúne bens, práticas e saberes importantes para a memória coletiva.'),
                                              ('Tópicos principais',
                                               'Patrimônio material, imaterial, memória, preservação, festas, saberes e lugares.'),
                                              ('Desenvolvimento do conteúdo',
                                               'Material inclui construções e objetos; imaterial inclui festas, músicas, receitas e modos '
                                               'de fazer.'),
                                              ('Exemplo para entender melhor',
                                               'Um centro histórico é material; uma festa popular pode ser imaterial.'),
                                              ('Resumo para revisar', 'Diferencie material e imaterial e explique a preservação.')],
 'Projeto artístico autoral': [('Introdução ao assunto', 'Projeto artístico autoral é uma criação planejada para expressar ideias.'),
                               ('Tópicos principais', 'Tema, intenção, técnica, materiais, processo criativo, registro e apresentação.'),
                               ('Desenvolvimento do conteúdo', 'O artista escolhe recursos e organiza etapas para comunicar uma mensagem.'),
                               ('Exemplo para entender melhor', 'Um cartaz ambiental pode usar colagem, desenho e frases curtas.'),
                               ('Resumo para revisar', 'Explique o que quis comunicar e quais escolhas fez.')],
 'Capacidades físicas e movimento': [('Introdução ao assunto',
                                      'Capacidades físicas são qualidades do corpo usadas em movimentos e esportes.'),
                                     ('Tópicos principais',
                                      'Força, resistência, velocidade, flexibilidade, coordenação, equilíbrio e agilidade.'),
                                     ('Desenvolvimento do conteúdo',
                                      'Cada capacidade ajuda em ações diferentes, como correr, saltar, equilibrar e coordenar gestos.'),
                                     ('Exemplo para entender melhor',
                                      'No futebol, usa-se velocidade, resistência, equilíbrio e coordenação.'),
                                     ('Resumo para revisar', 'Associe cada capacidade a movimentos reais.')],
 'Esportes coletivos e regras': [('Introdução ao assunto', 'Esportes coletivos envolvem cooperação com a equipe e oposição ao adversário.'),
                                 ('Tópicos principais', 'Fundamentos, tática, regras, arbitragem, cooperação e jogo limpo.'),
                                 ('Desenvolvimento do conteúdo', 'Regras organizam o jogo, reduzem conflitos e garantem segurança.'),
                                 ('Exemplo para entender melhor', 'No voleibol, a equipe organiza recepção, levantamento e ataque.'),
                                 ('Resumo para revisar', 'Diferencie fundamento técnico, estratégia e regra.')],
 'Jogos, brincadeiras e cultura corporal': [('Introdução ao assunto',
                                             'Jogos e brincadeiras fazem parte da cultura corporal e das tradições sociais.'),
                                            ('Tópicos principais',
                                             'Jogos populares, tradicionais, cooperativos, regras, adaptação e lazer.'),
                                            ('Desenvolvimento do conteúdo',
                                             'Brincadeiras variam por região e podem ser adaptadas para incluir todos.'),
                                            ('Exemplo para entender melhor',
                                             'Queimada, pega-pega e amarelinha podem ter regras diferentes em cada lugar.'),
                                            ('Resumo para revisar', 'Observe regras, objetivos e contexto cultural.')],
 'Ginástica e consciência corporal': [('Introdução ao assunto',
                                       'Ginástica desenvolve postura, força, flexibilidade, equilíbrio e controle corporal.'),
                                      ('Tópicos principais', 'Alongamento, postura, equilíbrio, rolamento, saltos, apoios e segurança.'),
                                      ('Desenvolvimento do conteúdo',
                                       'Consciência corporal é perceber limites, alinhamento e possibilidades de movimento.'),
                                      ('Exemplo para entender melhor',
                                       'Aquecimento e orientação reduzem riscos antes de uma sequência de ginástica.'),
                                      ('Resumo para revisar', 'Relacione movimento, segurança e percepção corporal.')],
 'Lutas, respeito e autocontrole': [('Introdução ao assunto',
                                     'Lutas são práticas corporais com técnicas, regras, respeito e autocontrole.'),
                                    ('Tópicos principais', 'Ataque, defesa, esquiva, equilíbrio, disciplina, segurança e ética.'),
                                    ('Desenvolvimento do conteúdo',
                                     'Luta orientada por regras não é violência; exige controle da força e respeito ao colega.'),
                                    ('Exemplo para entender melhor', 'Na capoeira, luta, música, jogo e cultura aparecem juntos.'),
                                    ('Resumo para revisar', 'Explique a diferença entre luta e agressão.')],
 'Danças brasileiras e diversidade cultural': [('Introdução ao assunto', 'Danças brasileiras expressam a diversidade cultural do país.'),
                                               ('Tópicos principais',
                                                'Frevo, maracatu, samba, quadrilha, carimbó, danças indígenas e afro-brasileiras.'),
                                               ('Desenvolvimento do conteúdo',
                                                'Cada dança possui história, música, figurino, movimentos e significados.'),
                                               ('Exemplo para entender melhor',
                                                'O frevo usa passos rápidos e sombrinha; a quadrilha liga-se às festas juninas.'),
                                               ('Resumo para revisar', 'Associe dança, região, ritmo e contexto.')],
 'Saúde, alimentação e atividade física': [('Introdução ao assunto',
                                            'Saúde envolve hábitos de movimento, alimentação, sono, hidratação e bem-estar.'),
                                           ('Tópicos principais',
                                            'Atividade física, sedentarismo, alimentação equilibrada, sono e prevenção.'),
                                           ('Desenvolvimento do conteúdo',
                                            'Exercícios fortalecem corpo e disposição; alimentação variada fornece energia e nutrientes.'),
                                           ('Exemplo para entender melhor',
                                            'Pouco sono, pouca água e sedentarismo podem causar cansaço e baixa concentração.'),
                                           ('Resumo para revisar', 'Relacione hábitos diários à qualidade de vida.')],
 'Inclusão, cooperação e ética no esporte': [('Introdução ao assunto',
                                              'Inclusão no esporte significa permitir a participação de todos com respeito às diferenças.'),
                                             ('Tópicos principais',
                                              'Adaptação, acessibilidade, cooperação, respeito, empatia e jogo limpo.'),
                                             ('Desenvolvimento do conteúdo',
                                              'Regras e materiais podem ser adaptados para garantir participação e segurança.'),
                                             ('Exemplo para entender melhor',
                                              'Uma bola maior ou tempo diferente pode facilitar a participação de colegas.'),
                                             ('Resumo para revisar', 'Explique como adaptar atividades para incluir todos.')]}


def material_fallback(subject_name, title, objective):
    return [
        ("Introdução ao assunto", f"O tema desta aula é {title}. Ele faz parte do estudo de {subject_name} e deve ser compreendido a partir de conceitos, exemplos e relações com situações reais."),
        ("Tópicos principais", "Os pontos principais são os conceitos centrais do tema, o vocabulário específico da matéria, exemplos de aplicação e relação com conteúdos anteriores."),
        ("Desenvolvimento do conteúdo", f"Para desenvolver o assunto, observe como {title.lower()} aparece em textos, problemas, mapas, experiências, práticas ou situações do cotidiano. O mais importante é entender o significado do conteúdo e saber explicá-lo."),
        ("Exemplo para entender melhor", "Um exemplo simples é analisar uma situação real relacionada ao tema e identificar quais conceitos da aula ajudam a compreendê-la."),
        ("Resumo para revisar", "Para revisar, registre as palavras-chave, explique o assunto com suas próprias palavras e resolva questões relacionadas ao tema.")
    ]

def lesson_sections(s,l):
    return MATERIAL_DIDATICO.get(l["title"], material_fallback(s["nome"], l["title"], l["objective"]))

def lesson_text(s,l):
    return [p for _, p in lesson_sections(s,l)]

def svg(s,l):
    return f'''<svg viewBox="0 0 640 360" width="100%"><rect x="20" y="20" width="600" height="320" rx="32" fill="#fff" stroke="#e2e8f0"/><circle cx="145" cy="170" r="76" fill="{s['cor']}" opacity=".15"/><text x="145" y="194" text-anchor="middle" font-size="76">{s['icone']}</text><rect x="260" y="90" width="260" height="28" rx="14" fill="{s['cor']}"/><rect x="260" y="138" width="310" height="18" rx="9" fill="#cbd5e1"/><rect x="260" y="176" width="280" height="18" rx="9" fill="#e2e8f0"/><rect x="260" y="214" width="230" height="18" rx="9" fill="#e2e8f0"/><text x="320" y="58" text-anchor="middle" font-size="20" font-family="Arial" font-weight="800">{l['title']}</text></svg>'''

def make_q(pergunta, alternativas, correta, exp):
    pares=list(enumerate(alternativas)); random.Random(pergunta).shuffle(pares)
    alts=[p[1] for p in pares]; c=[i for i,(idx,_) in enumerate(pares) if idx==correta][0]
    return {"q":pergunta,"a":alts,"c":c,"exp":exp}

def bank(lid):
    l=LESSON_BY_ID[lid]; s=SUBJECT_BY_ID[l["subject_id"]]; banco=[]
    bases=[
    (f"Qual é o tema principal da aula '{l['title']}' em {s['nome']}?",[l["title"],"Copiar sem compreender","Chutar respostas","Ignorar exemplos"],0,f"O tema é {l['title']}."),
    (f"Qual atitude ajuda mais no estudo de '{l['title']}'?",["Ler, assistir aos vídeos e praticar questões","Pular conteúdo","Estudar só depois da prova","Não revisar erros"],0,"Aprender exige leitura, prática e revisão."),
    (f"Na aula '{l['title']}', o objetivo principal é:",[l["objective"],"decorar sem entender","evitar exercícios","estudar outro ano"],0,l["objective"]),
    (f"Uma boa forma de revisar '{l['title']}' é:",["resolver exercícios e explicar o raciocínio","ignorar gabarito","não ler enunciado","responder sempre A"],0,"Resolver e explicar fortalece a aprendizagem."),
    (f"Sobre '{l['title']}', assinale a correta.",[f"Faz parte da progressão de {s['nome']} no 7º ano.","Não tem relação escolar.","Só se estuda sem exemplos.","Não permite prática."],0,"É parte da progressão do 7º ano."),
    (f"Quando o aluno erra uma questão sobre '{l['title']}', deve:",["consultar gabarito, reler e tentar novamente","desistir","apagar o conteúdo","não estudar"],0,"O erro orienta a revisão."),
    (f"Qual evidência de aprendizagem em '{l['title']}'?",["explicar o conceito com exemplo próprio","marcar sem ler","evitar exercícios","estudar sem atenção"],0,"Explicar com exemplo mostra compreensão."),
    (f"A progressão semanal em {s['nome']} serve para:",["organizar estudo em etapas coerentes","misturar conteúdos sem lógica","impedir revisão","substituir aulas"],0,"A progressão organiza do simples ao complexo."),
    (f"No estudo de '{l['title']}', os vídeos servem para:",["reforçar o conteúdo por outra explicação","substituir leitura","eliminar prática","garantir nota sem estudar"],0,"Vídeos ajudam na fixação."),
    (f"Para avançar após cada bloco de 4 aulas, o aluno precisa:",["fazer a prova e alcançar nota mínima 9","apenas abrir a página","sair do sistema","trocar login"],0,"A regra de avanço é nota mínima 9.")]
    for i in range(200):
        if s["id"]=="matematica" and i%10 in (0,3,7):
            a=5+i%20; b=2+i%8
            if "Porcentagem" in l["title"]:
                valor=a*10; perc=b*5; res=valor*perc/100
                banco.append(make_q(f"Quanto é {perc}% de {valor}?",[f"{res:.0f}",f"{res+10:.0f}",f"{res-5:.0f}",f"{valor+perc:.0f}"],0,f"{perc}% de {valor} = {res:.0f}."))
            elif "Equações" in l["title"]:
                x=a; total=x+b; banco.append(make_q(f"Resolva x + {b} = {total}.", [str(x),str(total),str(b),str(x+b)],0,f"x = {x}."))
            else:
                res=a+b; banco.append(make_q(f"Calcule {a} + {b}.",[str(res),str(res+1),str(res-2),str(a*b)],0,f"{a}+{b}={res}."))
        else:
            p,alts,c,e=bases[i%len(bases)]
            banco.append(make_q(p+f" Questão {i+1}.",alts,c,e))
    return banco

def can_access(uid,l):
    block=(l["week"]-1)//4
    if block==0: return True
    c=db()
    for b in range(1,block+1):
        r=c.execute("SELECT passed FROM block_progress WHERE user_id=? AND subject_id=? AND block=?",(uid,l["subject_id"],b)).fetchone()
        if not r or not r["passed"]: c.close(); return False
    c.close(); return True
def lp(uid,lid):
    c=db(); r=c.execute("SELECT * FROM lesson_progress WHERE user_id=? AND lesson_id=?",(uid,lid)).fetchone(); c.close(); return r
def bp(uid,sid,b):
    c=db(); r=c.execute("SELECT * FROM block_progress WHERE user_id=? AND subject_id=? AND block=?",(uid,sid,b)).fetchone(); c.close(); return r
def record_lesson(uid,l,score,acertos):
    now=datetime.now().isoformat(timespec="seconds"); passed=1 if score>=7 else 0; c=db()
    c.execute("INSERT INTO attempts(user_id,subject_id,lesson_id,kind,block,score,acertos,total,passed,created_at) VALUES(?,?,?,?,?,?,?,?,?,?)",(uid,l["subject_id"],l["id"],"lesson_quiz",None,score,acertos,30,passed,now))
    r=c.execute("SELECT * FROM lesson_progress WHERE user_id=? AND lesson_id=?",(uid,l["id"])).fetchone()
    if r: c.execute("UPDATE lesson_progress SET completed=?,best_score=?,attempts=?,updated_at=? WHERE user_id=? AND lesson_id=?",(1 if passed or r["completed"] else 0,max(r["best_score"],score),r["attempts"]+1,now,uid,l["id"]))
    else: c.execute("INSERT INTO lesson_progress VALUES(?,?,?,?,?,?,?)",(uid,l["id"],l["subject_id"],passed,score,1,now))
    c.commit(); c.close()
def record_block(uid,sid,b,score,acertos):
    now=datetime.now().isoformat(timespec="seconds"); passed=1 if score>=9 else 0; c=db()
    c.execute("INSERT INTO attempts(user_id,subject_id,lesson_id,kind,block,score,acertos,total,passed,created_at) VALUES(?,?,?,?,?,?,?,?,?,?)",(uid,sid,None,"block_exam",b,score,acertos,30,passed,now))
    r=c.execute("SELECT * FROM block_progress WHERE user_id=? AND subject_id=? AND block=?",(uid,sid,b)).fetchone()
    if r: c.execute("UPDATE block_progress SET passed=?,best_score=?,attempts=?,updated_at=? WHERE user_id=? AND subject_id=? AND block=?",(1 if passed or r["passed"] else 0,max(r["best_score"],score),r["attempts"]+1,now,uid,sid,b))
    else: c.execute("INSERT INTO block_progress VALUES(?,?,?,?,?,?,?)",(uid,sid,b,passed,score,1,now))
    c.commit(); c.close()
def stats(uid):
    total=sum(len(s["lessons"]) for s in SUBJECTS); blocks=sum((len(s["lessons"])+3)//4 for s in SUBJECTS); c=db()
    done=c.execute("SELECT COUNT(*) c FROM lesson_progress WHERE user_id=? AND completed=1",(uid,)).fetchone()["c"]
    bdone=c.execute("SELECT COUNT(*) c FROM block_progress WHERE user_id=? AND passed=1",(uid,)).fetchone()["c"]
    att=c.execute("SELECT COUNT(*) c FROM attempts WHERE user_id=?",(uid,)).fetchone()["c"]
    avg=c.execute("SELECT AVG(score) a FROM attempts WHERE user_id=?",(uid,)).fetchone()["a"] or 0
    best=c.execute("SELECT MAX(score) m FROM attempts WHERE user_id=?",(uid,)).fetchone()["m"] or 0; c.close()
    return {"total_lessons":total,"done":done,"blocks":blocks,"bdone":bdone,"att":att,"avg":round(avg,2),"best":round(best,2),"progress":round(done/total*100,1),"bprogress":round(bdone/blocks*100,1)}

BASE='''<!doctype html><html lang="pt-br"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{{ title }} | App 7º Ano</title><style>
:root{--line:#e2e8f0;--text:#0f172a;--muted:#64748b}*{box-sizing:border-box}body{margin:0;font-family:Inter,Arial,sans-serif;color:var(--text);background:radial-gradient(circle at 12% 8%,rgba(37,99,235,.30),transparent 28%),radial-gradient(circle at 82% 16%,rgba(22,163,74,.25),transparent 30%),linear-gradient(135deg,#020617,#0f172a 50%,#111827);min-height:100vh}a{text-decoration:none;color:inherit}.top{position:sticky;top:0;z-index:20;background:rgba(2,6,23,.86);backdrop-filter:blur(14px);border-bottom:1px solid rgba(255,255,255,.1)}.nav{max-width:1360px;margin:auto;padding:14px 22px;display:flex;justify-content:space-between;gap:16px;align-items:center}.brand{display:flex;gap:10px;align-items:center;color:white;font-weight:900}.mark{width:42px;height:42px;border-radius:15px;background:linear-gradient(135deg,#2563eb,#16a34a);display:grid;place-items:center}.links{display:flex;gap:8px;flex-wrap:wrap}.links a{color:#e5e7eb;border:1px solid rgba(255,255,255,.1);border-radius:999px;padding:8px 11px;font-size:13px}.hero{max-width:1360px;margin:auto;padding:52px 22px 26px;color:white}.eyebrow{display:inline-flex;padding:8px 12px;border:1px solid rgba(255,255,255,.14);border-radius:999px;background:rgba(255,255,255,.06);font-size:13px;color:#bfdbfe;margin-bottom:18px}h1{font-size:clamp(34px,6vw,70px);line-height:.98;margin:0 0 18px;letter-spacing:-.055em}.hero p{max-width:1080px;color:#cbd5e1;font-size:18px;line-height:1.65;margin:0}.container{max-width:1360px;margin:auto;padding:22px}.panel{background:rgba(255,255,255,.97);border-radius:28px;padding:26px;box-shadow:0 28px 90px rgba(2,6,23,.35);border:1px solid rgba(255,255,255,.7);margin-bottom:22px}.title{display:flex;justify-content:space-between;gap:14px;align-items:flex-end;margin-bottom:18px}.title h2{margin:0;font-size:28px}.hint{color:var(--muted);font-size:14px}.grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px}.card{background:white;border:1px solid var(--line);border-radius:22px;padding:18px;min-height:205px;transition:.2s;position:relative;overflow:hidden}.card:before{content:"";position:absolute;inset:0 0 auto 0;height:5px;background:var(--accent)}.card:hover{transform:translateY(-5px);box-shadow:0 18px 38px rgba(15,23,42,.12)}.icon{font-size:42px;margin:16px 0 12px}.card p{margin:0;color:#64748b;line-height:1.45;font-size:14px}.kpis{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:14px}.kpi{background:white;border:1px solid var(--line);border-radius:22px;padding:18px;position:relative;overflow:hidden}.kpi:before{content:"";position:absolute;inset:0 0 auto 0;height:5px;background:var(--c)}.kpi small{color:#64748b;font-weight:900}.kpi b{display:block;font-size:30px;margin:8px 0}.box,.question,.gabarito{background:white;border:1px solid var(--line);border-radius:22px;padding:18px}.box p{line-height:1.7;color:#334155}.study-section{margin-bottom:18px}.study-section h3{margin:0 0 8px;color:#0f172a}.study-section p{margin:0;line-height:1.8;color:#334155}.boxes{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}.table-wrap{overflow-x:auto}.table{width:100%;border-collapse:collapse}.table th,.table td{text-align:left;padding:13px 12px;border-bottom:1px solid var(--line);font-size:14px}.table th{background:#f8fafc}.user-row:hover{background:#eff6ff;outline:2px solid #bfdbfe;outline-offset:-2px}.badge{display:inline-flex;padding:8px 10px;border-radius:999px;background:#f8fafc;border:1px solid var(--line);font-size:13px;font-weight:900;margin:3px}.badge.ok{background:#dcfce7;color:#166534}.badge.lock{background:#fee2e2;color:#991b1b}.badge.warn{background:#fef3c7;color:#92400e}.btn,button.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;padding:12px 16px;border-radius:999px;font-weight:900;border:1px solid var(--line);background:white;cursor:pointer;font-size:14px}.btn.primary{background:linear-gradient(135deg,#2563eb,#16a34a);color:white;border:0}.btn.danger{background:#dc2626;color:white;border-color:#dc2626}.actions{display:flex;gap:12px;margin-top:20px;flex-wrap:wrap}.form{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}label{display:block;font-size:13px;font-weight:850;margin-bottom:7px;color:#334155}input,select,textarea{width:100%;border:1px solid var(--line);border-radius:15px;padding:13px;background:#f8fafc;font-size:15px;font-family:inherit}textarea{min-height:120px}.full{grid-column:1/-1}.question{margin-bottom:14px;text-align:left}.question h3{margin:0 0 12px;text-align:left}.alts{display:grid;gap:9px;text-align:left}.alt{display:flex!important;justify-content:flex-start;align-items:flex-start;gap:10px;background:#f8fafc;border:1px solid var(--line);border-radius:16px;padding:12px;color:#334155;text-align:left}.alt input[type=radio]{width:auto;min-width:auto;flex:0 0 auto;margin:3px 0 0 0;padding:0}.alt span{display:block;text-align:left;line-height:1.45}.result{background:#0f172a;color:white;border-radius:28px;padding:26px;margin-bottom:22px}.score{font-size:64px;font-weight:950;letter-spacing:-.06em;margin:10px 0}.oktext{color:#166534;font-weight:900}.badtext{color:#991b1b;font-weight:900}.flash{background:#ecfdf5;color:#166534;border:1px solid #bbf7d0;border-radius:18px;padding:14px 16px;margin-bottom:16px;font-weight:800}.footer{color:#94a3b8;text-align:center;padding:30px 22px 44px;font-size:13px}@media(max-width:1150px){.grid{grid-template-columns:repeat(2,minmax(0,1fr))}.kpis{grid-template-columns:repeat(2,minmax(0,1fr))}.boxes{grid-template-columns:1fr}}@media(max-width:700px){.grid,.kpis,.form{grid-template-columns:1fr}.nav{align-items:flex-start;flex-direction:column}.panel{padding:18px}.score{font-size:46px}}

.password-wrapper{position:relative;width:100%}
.password-wrapper input{padding-right:52px!important}
.eye-toggle{
    position:absolute;right:10px;top:50%;transform:translateY(-50%);
    border:0;background:transparent;cursor:pointer;
    width:38px;height:38px;border-radius:12px;display:grid;place-items:center;
    color:#475569;padding:0
}
.eye-toggle svg{width:21px;height:21px;stroke:currentColor;stroke-width:2;fill:none;stroke-linecap:round;stroke-linejoin:round}
.eye-toggle:hover{background:#e2e8f0;color:#0f172a}

</style></head><body><header class="top"><nav class="nav"><a class="brand" href="{{ url_for('dashboard') if user else url_for('login') }}"><span class="mark">🎓</span><span>App 7º Ano BNCC</span></a><div class="links">{% if user %}<a href="{{ url_for('dashboard') }}">Acompanhamento</a><a href="{{ url_for('subjects') }}">Matérias</a><a href="{{ url_for('change_password') }}">Alterar senha</a>{% if user.role=="admin" %}<a href="{{ url_for('admin') }}">Admin</a><a href="{{ url_for('admin_approvals') }}">Aprovações</a><a href="{{ url_for('admin_delete_requests') }}">Solicitações</a>{% else %}<a href="{{ url_for('request_account_deletion') }}">Solicitar exclusão</a>{% endif %}<a href="{{ url_for('logout') }}">Sair</a>{% else %}<a href="{{ url_for('login') }}">Login</a><a href="{{ url_for('register') }}">Cadastro</a>{% endif %}</div></nav></header>{{ body|safe }}
<script>
document.addEventListener("DOMContentLoaded", function(){
    const eyeOpenIcon = `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12Z"></path><circle cx="12" cy="12" r="3"></circle></svg>`;
    const eyeOffIcon = `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 3l18 18"></path><path d="M10.6 10.6A3 3 0 0 0 13.4 13.4"></path><path d="M9.9 4.2A10.5 10.5 0 0 1 12 4c6.5 0 10 8 10 8a17.8 17.8 0 0 1-3.1 4.1"></path><path d="M6.2 6.2C3.5 8.1 2 12 2 12s3.5 8 10 8a10.6 10.6 0 0 0 5-1.2"></path></svg>`;

    const passwordInputs = document.querySelectorAll('input[type="password"]');
    passwordInputs.forEach(function(input, index){
        if(input.dataset.eyeReady === "1") return;

        const wrapper = document.createElement("div");
        wrapper.className = "password-wrapper";

        input.parentNode.insertBefore(wrapper, input);
        wrapper.appendChild(input);

        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "eye-toggle";
        btn.setAttribute("aria-label", "Mostrar senha");
        btn.setAttribute("title", "Mostrar senha");
        btn.innerHTML = eyeOpenIcon;

        btn.addEventListener("click", function(){
            const showing = input.type === "text";
            input.type = showing ? "password" : "text";
            btn.innerHTML = showing ? eyeOpenIcon : eyeOffIcon;
            btn.setAttribute("aria-label", showing ? "Mostrar senha" : "Ocultar senha");
            btn.setAttribute("title", showing ? "Mostrar senha" : "Ocultar senha");
            input.focus();
        });

        wrapper.appendChild(btn);
        input.dataset.eyeReady = "1";
    });
});
</script>

<footer class="footer">Aplicação educacional local baseada na organização por áreas e componentes da BNCC.</footer></body></html>'''
def page(title,body):
    # Renderiza o corpo primeiro para processar links internos como url_for('register').
    rendered_body = render_template_string(body)
    return render_template_string(BASE,title=title,body=rendered_body,user=user())

@app.route("/")
def home(): return redirect(url_for("dashboard") if user() else url_for("login"))
@app.route("/cadastro",methods=["GET","POST"])
def register():
    if request.method=="POST":
        username=request.form.get("username","").strip()
        password=request.form.get("password","").strip()
        name=request.form.get("name","").strip()
        if not username or not password or not name:
            flash("Preencha nome, login e senha.")
            return redirect(url_for("register"))
        c=db()
        try:
            c.execute(
                "INSERT INTO users(username,password_hash,role,name,email,school,turma,created_at,approved,approved_by,approved_at) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                (username,generate_password_hash(password),"student",name,request.form.get("email",""),request.form.get("school",""),request.form.get("turma",""),datetime.now().isoformat(timespec="seconds"),0,None,"")
            )
            c.commit()
            flash("Cadastro enviado. Aguarde a aprovação de um administrador para conseguir entrar.")
            return redirect(url_for("login", selected=username))
        except sqlite3.IntegrityError:
            flash("Usuário já existe.")
        finally:
            c.close()
    return page("Cadastro",'''<section class="hero"><div class="eyebrow">Primeiro acesso</div><h1>Cadastro do aluno</h1><p>Informe os dados básicos. Todo novo cadastro precisa ser aprovado por pelo menos um administrador antes do primeiro acesso.</p></section><main class="container"><section class="panel">{% with m=get_flashed_messages() %}{% for x in m %}<div class="flash">{{ x }}</div>{% endfor %}{% endwith %}<form method="post"><div class="form"><div><label>Nome completo</label><input name="name" required></div><div><label>E-mail</label><input name="email"></div><div><label>Escola</label><input name="school"></div><div><label>Turma</label><input name="turma"></div><div><label>Login</label><input name="username" required></div><div><label>Senha</label><input name="password" type="password" required></div></div><div class="actions"><button class="btn primary">Enviar cadastro para aprovação</button><a class="btn" href="{{ url_for('login') }}">Já tenho login</a></div></form></section></main>''')
@app.route("/login",methods=["GET","POST"])
def login():
    search_text = request.args.get("q","").strip()
    selected_username = request.args.get("selected","").strip()
    users_list = list_users_alpha(search_text)

    if request.method=="POST":
        c=db()
        u=c.execute("SELECT * FROM users WHERE username=?",(request.form["username"],)).fetchone()
        c.close()
        if u and check_password_hash(u["password_hash"],request.form["password"]):
            if u["role"] != "admin" and not u["approved"]:
                selected_username = request.form.get("username","").strip()
                flash("Cadastro encontrado, mas ainda pendente de aprovação por um administrador.")
            else:
                session["user_id"]=u["id"]
                return redirect(url_for("admin") if u["role"]=="admin" else url_for("dashboard"))
        else:
            selected_username = request.form.get("username","").strip()
            flash("Login ou senha inválidos.")

    body = render_template_string('''<section class="hero"><div class="eyebrow">Acesso</div><h1>Entrar no aplicativo</h1><p>Clique em um usuário da lista para preencher automaticamente o login. Novos cadastros só conseguem entrar após aprovação de um administrador.</p></section>
    <main class="container">
    <section class="panel" id="form-login">{% with m=get_flashed_messages() %}{% for x in m %}<div class="flash">{{ x }}</div>{% endfor %}{% endwith %}
    <div class="title"><div><h2>Login selecionado</h2><span class="hint">Ao clicar em um usuário abaixo, o login será preenchido aqui e o cursor irá para o campo de senha.</span></div></div>
    <form method="post"><div class="form"><div><label>Login</label><input id="usernameInput" name="username" value="{{ selected_username }}" required></div><div><label>Senha</label><input id="passwordInput" name="password" type="password" required placeholder="Digite a senha do usuário selecionado"></div></div><div class="actions"><button class="btn primary">Entrar</button><a class="btn" href="{{ url_for('register') }}">Criar cadastro</a></div></form>
    {% if selected_username %}<div style="margin-top:12px;"><span class="badge ok">Usuário selecionado: {{ selected_username }}</span></div>{% endif %}
    </section>

    <section class="panel"><div class="title"><div><h2>Usuários cadastrados</h2><span class="hint">Lista em ordem alfabética. Clique em um usuário para preencher o login.</span></div></div>
    <form method="get" action="{{ url_for('login') }}" style="margin-bottom:16px;"><div class="form"><div><label>Pesquisar por nome/login</label><input name="q" value="{{ search_text }}" placeholder="Digite parte do nome do usuário"></div><div style="display:flex;align-items:end;gap:10px;"><button class="btn primary" type="submit">Pesquisar</button><a class="btn" href="{{ url_for('login') }}">Limpar</a></div></div></form>
    <div class="table-wrap"><table class="table"><thead><tr><th>Nome</th><th>Login</th><th>Perfil</th><th>Status</th><th>Turma</th><th>Escola</th><th>Ação</th></tr></thead><tbody>
    {% for u in users_list %}
    <tr class="user-row" data-username="{{ u.username }}" style="cursor:pointer;" onclick="selectUser('{{ u.username }}')">
        <td><strong>{{ u.name }}</strong></td>
        <td>{{ u.username }}</td>
        <td>{% if u.role=="admin" %}<span class="badge">Administrador</span>{% else %}<span class="badge">Aluno</span>{% endif %}</td>
        <td>{% if u.role=="admin" or u.approved %}<span class="badge ok">Aprovado</span>{% else %}<span class="badge warn">Pendente</span>{% endif %}</td>
        <td>{{ u.turma or "—" }}</td>
        <td>{{ u.school or "—" }}</td>
        <td><button type="button" class="btn primary" onclick="event.stopPropagation(); selectUser('{{ u.username }}')">Usar este login</button></td>
    </tr>
    {% endfor %}
    {% if not users_list %}<tr><td colspan="7">Nenhum usuário encontrado.</td></tr>{% endif %}
    </tbody></table></div>
    <div class="box" style="margin-top:16px;"><p><strong>Observação:</strong> o aplicativo não exibe senhas. Ao clicar no usuário, o login é preenchido e a senha deve ser digitada. Cadastros pendentes não entram até aprovação administrativa.</p></div>
    </section></main>

    <script>
    function selectUser(username){
        const userInput = document.getElementById("usernameInput");
        const passInput = document.getElementById("passwordInput");
        userInput.value = username;
        document.getElementById("form-login").scrollIntoView({behavior:"smooth", block:"start"});
        setTimeout(function(){ passInput.focus(); }, 350);
        const url = new URL(window.location.href);
        url.searchParams.set("selected", username);
        window.history.replaceState({}, "", url);
    }
    window.addEventListener("DOMContentLoaded", function(){
        const selected = "{{ selected_username }}";
        if(selected){
            const passInput = document.getElementById("passwordInput");
            document.getElementById("form-login").scrollIntoView({behavior:"smooth", block:"start"});
            setTimeout(function(){ passInput.focus(); }, 350);
        }
    });
    </script>
    ''', users_list=users_list, search_text=search_text, selected_username=selected_username)
    return page("Login", body)
@app.route("/logout")
def logout(): session.clear(); return redirect(url_for("login"))
@app.route("/dashboard")
def dashboard():
    g=guard()
    if g: return g
    u=user()
    if u["role"]=="admin": return redirect(url_for("admin"))
    st=stats(u["id"]); rows=[]
    for s in SUBJECTS:
        done=sum(1 for i in range(1,len(s["lessons"])+1) if (lp(u["id"],f"{s['id']}_{i}") and lp(u["id"],f"{s['id']}_{i}")["completed"]))
        blocks=sum(1 for b in range(1,(len(s["lessons"])+3)//4+1) if (bp(u["id"],s["id"],b) and bp(u["id"],s["id"],b)["passed"]))
        rows.append({"s":s,"done":done,"total":len(s["lessons"]),"blocks":blocks,"bt":(len(s["lessons"])+3)//4})
    c=db(); recent=c.execute("SELECT * FROM attempts WHERE user_id=? ORDER BY id DESC LIMIT 8",(u["id"],)).fetchall(); c.close()
    body=render_template_string('''<section class="hero"><div class="eyebrow">Acompanhamento geral</div><h1>Olá, {{ u.name }}</h1><p>Veja evolução por matéria, simulados, notas e provas de bloco.</p></section><main class="container"><section class="panel"><div class="kpis"><div class="kpi" style="--c:#2563eb"><small>Progresso</small><b>{{ st.progress }}%</b><span class="hint">{{ st.done }}/{{ st.total_lessons }} aulas</span></div><div class="kpi" style="--c:#16a34a"><small>Blocos</small><b>{{ st.bprogress }}%</b><span class="hint">{{ st.bdone }}/{{ st.blocks }}</span></div><div class="kpi" style="--c:#f59e0b"><small>Tentativas</small><b>{{ st.att }}</b></div><div class="kpi" style="--c:#7c3aed"><small>Média</small><b>{{ st.avg }}</b></div><div class="kpi" style="--c:#0f766e"><small>Melhor</small><b>{{ st.best }}</b></div><div class="kpi" style="--c:#dc2626"><small>Avanço</small><b>9,0</b><span class="hint">mínimo por bloco</span></div></div></section><section class="panel"><div class="title"><div><h2>Matérias</h2></div></div><div class="grid">{% for r in rows %}<a class="card" style="--accent:{{ r.s.cor }}" href="{{ url_for('subject_page', subject_id=r.s.id) }}"><div class="icon">{{ r.s.icone }}</div><h3>{{ r.s.nome }}</h3><p>{{ r.s.desc }}</p><span class="badge">{{ r.done }}/{{ r.total }} aulas</span><span class="badge">{{ r.blocks }}/{{ r.bt }} blocos</span></a>{% endfor %}</div></section><section class="panel"><div class="title"><div><h2>Últimas tentativas</h2></div></div><div class="table-wrap"><table class="table"><thead><tr><th>Data</th><th>Tipo</th><th>Matéria</th><th>Nota</th><th>Acertos</th><th>Status</th></tr></thead><tbody>{% for a in recent %}<tr><td>{{ a.created_at }}</td><td>{{ "Prova" if a.kind=="block_exam" else "Simulado" }}</td><td>{{ a.subject_id }}</td><td>{{ a.score }}</td><td>{{ a.acertos }}/{{ a.total }}</td><td>{% if a.passed %}<span class="badge ok">Aprovado</span>{% else %}<span class="badge warn">Registrado</span>{% endif %}</td></tr>{% endfor %}</tbody></table></div></section></main>''',u=u,st=st,rows=rows,recent=recent)
    return page("Acompanhamento",body)
@app.route("/materias")
def subjects():
    g=guard()
    if g: return g
    body=render_template_string('''<section class="hero"><div class="eyebrow">Conteúdo programático</div><h1>Matérias do 7º ano</h1><p>Aulas semanais em progressão; a cada 4 aulas, prova com mínimo 9.</p></section><main class="container"><section class="panel"><div class="grid">{% for s in subjects %}<a class="card" style="--accent:{{ s.cor }}" href="{{ url_for('subject_page', subject_id=s.id) }}"><div class="icon">{{ s.icone }}</div><h3>{{ s.nome }}</h3><p>{{ s.desc }}</p><span class="badge">{{ s.area }}</span></a>{% endfor %}</div></section></main>''',subjects=SUBJECTS)
    return page("Matérias",body)
@app.route("/materia/<subject_id>")
def subject_page(subject_id):
    g=guard()
    if g: return g
    u=user(); s=SUBJECT_BY_ID.get(subject_id)
    if not s: abort(404)
    rows=[]
    for i,(t,o) in enumerate(s["lessons"],1):
        l=LESSON_BY_ID[f"{subject_id}_{i}"]; rows.append({"l":l,"p":lp(u["id"],l["id"]),"access":can_access(u["id"],l)})
    blocks=[{"b":b,"p":bp(u["id"],subject_id,b)} for b in range(1,(len(s["lessons"])+3)//4+1)]
    body=render_template_string('''<section class="hero"><div class="eyebrow">{{ s.area }}</div><h1>{{ s.icone }} {{ s.nome }}</h1><p>{{ s.desc }}</p></section><main class="container"><section class="panel"><div class="table-wrap"><table class="table"><thead><tr><th>Semana</th><th>Aula</th><th>Objetivo</th><th>Status</th><th>Ação</th></tr></thead><tbody>{% for r in rows %}<tr><td>{{ r.l.week }}</td><td><strong>{{ r.l.title }}</strong></td><td>{{ r.l.objective }}</td><td>{% if not r.access %}<span class="badge lock">Bloqueada</span>{% elif r.p and r.p.completed %}<span class="badge ok">Concluída</span>{% else %}<span class="badge warn">Disponível</span>{% endif %}</td><td>{% if r.access %}<a class="btn primary" href="{{ url_for('lesson_page', lesson_id=r.l.id) }}">Abrir</a>{% else %}<span class="hint">Passe no bloco anterior</span>{% endif %}</td></tr>{% endfor %}</tbody></table></div></section><section class="panel"><div class="title"><div><h2>Provas de bloco</h2><span class="hint">Nota mínima 9 para liberar o próximo bloco.</span></div></div><div class="grid">{% for x in blocks %}<div class="card" style="--accent:{{ s.cor }}"><div class="icon">🧪</div><h3>Bloco {{ x.b }}</h3><p>Avalia aulas {{ (x.b-1)*4+1 }} a {{ x.b*4 }}.</p>{% if x.p and x.p.passed %}<span class="badge ok">Aprovado: {{ x.p.best_score }}</span>{% elif x.p %}<span class="badge warn">Melhor: {{ x.p.best_score }}</span>{% else %}<span class="badge">Não realizada</span>{% endif %}<div class="actions"><a class="btn primary" href="{{ url_for('block_exam', subject_id=s.id, block=x.b, reset=1) }}">Fazer prova</a></div></div>{% endfor %}</div></section></main>''',s=s,rows=rows,blocks=blocks)
    return page(s["nome"],body)
@app.route("/aula/<lesson_id>")
def lesson_page(lesson_id):
    g=guard()
    if g: return g
    u=user(); l=LESSON_BY_ID.get(lesson_id)
    if not l: abort(404)
    if not can_access(u["id"],l): return redirect(url_for("subject_page",subject_id=l["subject_id"]))
    s=SUBJECT_BY_ID[l["subject_id"]]; videos=yt(s["nome"],l["title"])
    body=render_template_string('''<section class="hero"><div class="eyebrow">{{ s.nome }} • Semana {{ l.week }}</div><h1>{{ l.title }}</h1><p>{{ l.objective }}</p></section><main class="container"><section class="panel"><div class="boxes"><div class="box"><h2>Material de leitura da aula</h2><p class="hint">Leia antes de assistir aos vídeos e responder ao simulado.</p>{% for sec in sections %}<div class="study-section"><h3>{{ sec[0] }}</h3><p>{{ sec[1] }}</p></div>{% endfor %}</div><div class="box"><h3>Ilustração</h3>{{ svg|safe }}</div></div></section><section class="panel"><div class="title"><div><h2>Vídeos para fixação</h2></div></div><div class="grid">{% for v in videos %}<a class="card" style="--accent:{{ s.cor }}" href="{{ v.url }}" target="_blank"><div class="icon">▶️</div><h3>{{ v.titulo }}</h3><p>{{ l.title }}</p></a>{% endfor %}</div></section><section class="panel"><h2>Prática</h2><p>Banco com 200 questões. O simulado sorteia 30.</p><div class="actions"><a class="btn primary" href="{{ url_for('lesson_quiz', lesson_id=l.id, reset=1) }}">Fazer simulado</a><a class="btn" href="{{ url_for('subject_page', subject_id=s.id) }}">Voltar</a></div></section></main>''',s=s,l=l,sections=lesson_sections(s,l),videos=videos,svg=svg(s,l))
    return page(l["title"],body)
def session_questions(key,pool):
    if request.method=="GET" and request.args.get("reset")=="1": session[key]=random.sample(range(pool),30)
    if key not in session or len(session[key])!=30: session[key]=random.sample(range(pool),30)
    session.modified=True; return session[key]
def quiz_template(kind,s,l,qs,resultado,respostas,reset_url,subtitle):
    body=render_template_string('''<section class="hero"><div class="eyebrow">{{ s.nome }} • {{ kind }}</div><h1>{{ l.title }}</h1><p>{{ subtitle }}</p></section><main class="container">{% if resultado %}<section class="result"><div class="eyebrow">Resultado</div><h2 style="margin:0;color:white;">Você acertou {{ resultado.acertos }} de 30</h2><div class="score">{{ resultado.nota }}/10</div>{% if resultado.passed is defined %}{% if resultado.passed %}<p style="color:#bbf7d0;font-weight:900">Aprovado. Próximo bloco liberado.</p>{% else %}<p style="color:#fecaca;font-weight:900">Não aprovado. Nota mínima 9.</p>{% endif %}{% endif %}<div class="actions"><a class="btn primary" href="{{ reset_url }}">Nova tentativa</a><a class="btn" href="{{ url_for('subject_page', subject_id=s.id) }}">Voltar</a></div></section>{% else %}<section class="panel"><div class="title"><div><h2>Questões sorteadas</h2><span class="hint">30 questões aleatórias.</span></div><a class="btn" href="{{ reset_url }}">Sortear outras</a></div><span class="badge">Banco: 200 por aula</span></section>{% endif %}<section class="panel"><form method="post">{% for q in qs %}{% set qi=loop.index0 %}<div class="question"><h3>{{ loop.index }}. {{ q.q }}</h3><div class="alts">{% for alt in q.a %}<label class="alt"><input type="radio" name="q{{ qi }}" value="{{ loop.index0 }}" {% if respostas.get(qi)==loop.index0|string %}checked{% endif %}><span>{{ ["A","B","C","D"][loop.index0] }}) {{ alt }}</span></label>{% endfor %}</div></div>{% endfor %}{% if not resultado %}<button class="btn primary">Corrigir e ver nota</button>{% else %}<a class="btn primary" href="{{ reset_url }}">Nova tentativa</a>{% endif %}</form></section>{% if resultado %}<section class="panel"><h2>Gabarito comentado</h2>{% for d in resultado.detalhes %}<div class="gabarito"><h3>{{ d.n }}. {{ d.q }}</h3>{% if d.ok %}<div class="oktext">Você acertou.</div>{% else %}<div class="badtext">Você errou ou deixou em branco.</div>{% endif %}<p><strong>Resposta correta:</strong> {{ ["A","B","C","D"][d.c] }}) {{ d.a[d.c] }}</p>{% if d.u is not none %}<p><strong>Sua resposta:</strong> {{ ["A","B","C","D"][d.u] }}) {{ d.a[d.u] }}</p>{% else %}<p><strong>Sua resposta:</strong> em branco.</p>{% endif %}<p><strong>Comentário:</strong> {{ d.exp }}</p></div>{% endfor %}</section>{% endif %}</main>''',kind=kind,s=s,l=l,qs=qs,resultado=resultado,respostas=respostas,reset_url=reset_url,subtitle=subtitle)
    return page(kind,body)
@app.route("/aula/<lesson_id>/simulado",methods=["GET","POST"])
def lesson_quiz(lesson_id):
    g=guard()
    if g: return g
    u=user(); l=LESSON_BY_ID[lesson_id]; s=SUBJECT_BY_ID[l["subject_id"]]; b=bank(lesson_id)
    idx=session_questions(f"quiz_{lesson_id}",len(b)); qs=[b[i] for i in idx]; resultado=None; respostas={}
    if request.method=="POST":
        ac=0; det=[]
        for i,qx in enumerate(qs):
            raw=request.form.get(f"q{i}"); respostas[i]=raw; user_ans=int(raw) if raw is not None else None; ok=(user_ans==qx["c"]); ac+=1 if ok else 0
            det.append({"n":i+1,"q":qx["q"],"a":qx["a"],"u":user_ans,"c":qx["c"],"ok":ok,"exp":qx["exp"]})
        nota=round(ac/30*10,2); record_lesson(u["id"],l,nota,ac); resultado={"acertos":ac,"nota":nota,"detalhes":det}
    return quiz_template("Simulado da aula",s,l,qs,resultado,respostas,url_for("lesson_quiz",lesson_id=lesson_id,reset=1),"Banco da aula: 200 questões. Sorteio: 30 questões.")
@app.route("/materia/<subject_id>/prova/<int:block>",methods=["GET","POST"])
def block_exam(subject_id,block):
    g=guard()
    if g: return g
    u=user(); s=SUBJECT_BY_ID[subject_id]
    if block>1 and not (bp(u["id"],subject_id,block-1) and bp(u["id"],subject_id,block-1)["passed"]): return redirect(url_for("subject_page",subject_id=subject_id))
    lids=[f"{subject_id}_{i}" for i in range((block-1)*4+1,min(block*4,len(s["lessons"]))+1)]
    combined=[]
    for lid in lids: combined.extend(bank(lid))
    idx=session_questions(f"block_{subject_id}_{block}",len(combined)); qs=[combined[i] for i in idx]; resultado=None; respostas={}
    l={"title":f"Prova de bloco {block}","id":None}
    if request.method=="POST":
        ac=0; det=[]
        for i,qx in enumerate(qs):
            raw=request.form.get(f"q{i}"); respostas[i]=raw; user_ans=int(raw) if raw is not None else None; ok=(user_ans==qx["c"]); ac+=1 if ok else 0
            det.append({"n":i+1,"q":qx["q"],"a":qx["a"],"u":user_ans,"c":qx["c"],"ok":ok,"exp":qx["exp"]})
        nota=round(ac/30*10,2); record_block(u["id"],subject_id,block,nota,ac); resultado={"acertos":ac,"nota":nota,"detalhes":det,"passed":nota>=9}
    return quiz_template(f"Prova de bloco {block}",s,l,qs,resultado,respostas,url_for("block_exam",subject_id=subject_id,block=block,reset=1),"Prova obrigatória: nota mínima 9,0 para liberar o próximo bloco.")
@app.route("/admin")
def admin():
    g=admin_guard()
    if g: return g
    search_text = request.args.get("q","").strip()
    users = list_users_alpha(search_text)
    c=db()
    attempts=c.execute("SELECT COUNT(*) c FROM attempts").fetchone()["c"]
    avg=c.execute("SELECT AVG(score) a FROM attempts").fetchone()["a"] or 0
    total_students=c.execute("SELECT COUNT(*) c FROM users WHERE role='student'").fetchone()["c"]
    total_admins=c.execute("SELECT COUNT(*) c FROM users WHERE role='admin'").fetchone()["c"]
    pending_requests_count=c.execute("SELECT COUNT(*) c FROM delete_requests WHERE status='pending'").fetchone()["c"]
    pending_approvals_count=c.execute("SELECT COUNT(*) c FROM users WHERE role!='admin' AND approved=0").fetchone()["c"]
    c.close()
    rows=[{"u":u,"st":stats(u["id"])} for u in users]
    body=render_template_string('''<section class="hero"><div class="eyebrow">Admin</div><h1>Acompanhamento dos usuários</h1><p>Visualize usuários, aprove novos cadastros, pesquise por nome/login e edite dados de alunos e administradores.</p></section><main class="container">
    <section class="panel"><div class="kpis"><div class="kpi" style="--c:#2563eb"><small>Usuários listados</small><b>{{ rows|length }}</b></div><div class="kpi" style="--c:#16a34a"><small>Alunos cadastrados</small><b>{{ total_students }}</b></div><div class="kpi" style="--c:#7c3aed"><small>Administradores</small><b>{{ total_admins }}</b></div><div class="kpi" style="--c:#f59e0b"><small>Cadastros pendentes</small><b>{{ pending_approvals_count }}</b><span class="hint"><a href="{{ url_for('admin_approvals') }}">Aprovar cadastros</a></span></div><div class="kpi" style="--c:#dc2626"><small>Solicitações de exclusão</small><b>{{ pending_requests_count }}</b><span class="hint"><a href="{{ url_for('admin_delete_requests') }}">Ver solicitações</a></span></div><div class="kpi" style="--c:#0f766e"><small>Média geral</small><b>{{ avg|round(2) }}</b></div></div></section>

    <section class="panel"><div class="title"><div><h2>Usuários cadastrados</h2><span class="hint">Ordenados alfabeticamente por nome. Use a pesquisa para localizar rapidamente.</span></div></div>
    <form method="get" action="{{ url_for('admin') }}" style="margin-bottom:16px;"><div class="form"><div><label>Pesquisar por nome/login</label><input name="q" value="{{ search_text }}" placeholder="Ex.: Maria, João, admin"></div><div style="display:flex;align-items:end;gap:10px;"><button class="btn primary" type="submit">Pesquisar</button><a class="btn" href="{{ url_for('admin') }}">Limpar</a></div></div></form>
    <div class="table-wrap"><table class="table"><thead><tr><th>Nome</th><th>Login</th><th>Perfil</th><th>Status</th><th>Turma</th><th>Escola</th><th>Progresso</th><th>Blocos</th><th>Média</th><th>Ação</th></tr></thead><tbody>{% for r in rows %}<tr><td><strong>{{ r.u.name }}</strong></td><td>{{ r.u.username }}</td><td>{% if r.u.role=="admin" %}<span class="badge">Administrador</span>{% else %}<span class="badge">Aluno</span>{% endif %}</td><td>{% if r.u.role=="admin" or r.u.approved %}<span class="badge ok">Aprovado</span>{% else %}<span class="badge warn">Pendente</span>{% endif %}</td><td>{{ r.u.turma or "—" }}</td><td>{{ r.u.school or "—" }}</td><td>{{ r.st.progress }}%</td><td>{{ r.st.bdone }}/{{ r.st.blocks }}</td><td>{{ r.st.avg }}</td><td>
<a class="btn primary" href="{{ url_for('admin_student', user_id=r.u.id) }}">Detalhar</a>
<a class="btn" href="{{ url_for('admin_edit_user', user_id=r.u.id) }}">Editar</a>
{% if r.u.role!="admin" and not r.u.approved %}
<form method="post" action="{{ url_for('admin_approve_user', user_id=r.u.id) }}" style="display:inline;"><button class="btn primary" type="submit">Aprovar</button></form>
{% endif %}
{% if r.u.id != current_user_id %}
<form method="post" action="{{ url_for('admin_delete_user', user_id=r.u.id) }}" style="display:inline;" onsubmit="return confirm('Tem certeza que deseja excluir esta conta e todo o histórico dela?');"><button class="btn danger" type="submit">Excluir</button></form>
{% else %}<span class="badge warn">Sua conta</span>{% endif %}
</td></tr>{% endfor %}{% if not rows %}<tr><td colspan="10">Nenhum usuário encontrado.</td></tr>{% endif %}</tbody></table></div></section></main>''',rows=rows,attempts=attempts,avg=avg,total_students=total_students,total_admins=total_admins,pending_requests_count=pending_requests_count,pending_approvals_count=pending_approvals_count,search_text=search_text,current_user_id=user()["id"])
    return page("Admin",body)
@app.route("/admin/aluno/<int:user_id>")
def admin_student(user_id):
    g=admin_guard()
    if g: return g
    c=db(); stu=c.execute("SELECT * FROM users WHERE id=?",(user_id,)).fetchone(); att=c.execute("SELECT * FROM attempts WHERE user_id=? ORDER BY id DESC",(user_id,)).fetchall(); c.close()
    if not stu: abort(404)
    st=stats(user_id)
    body=render_template_string('''<section class="hero"><div class="eyebrow">Usuário</div><h1>{{ stu.name }}</h1><p>Perfil: {{ "Administrador" if stu.role=="admin" else "Aluno" }} • Status: {{ "Aprovado" if stu.role=="admin" or stu.approved else "Pendente" }} • {{ stu.school or "—" }} • {{ stu.turma or "—" }} • {{ stu.email or "—" }}</p></section><main class="container"><section class="panel"><div class="kpis"><div class="kpi" style="--c:#2563eb"><small>Progresso</small><b>{{ st.progress }}%</b></div><div class="kpi" style="--c:#16a34a"><small>Blocos</small><b>{{ st.bdone }}/{{ st.blocks }}</b></div><div class="kpi" style="--c:#f59e0b"><small>Média</small><b>{{ st.avg }}</b></div><div class="kpi" style="--c:#7c3aed"><small>Melhor</small><b>{{ st.best }}</b></div></div></section><section class="panel"><div class="table-wrap"><table class="table"><thead><tr><th>Data</th><th>Tipo</th><th>Matéria</th><th>Aula</th><th>Bloco</th><th>Nota</th><th>Acertos</th><th>Status</th></tr></thead><tbody>{% for a in att %}<tr><td>{{ a.created_at }}</td><td>{{ a.kind }}</td><td>{{ a.subject_id }}</td><td>{{ a.lesson_id or "—" }}</td><td>{{ a.block or "—" }}</td><td>{{ a.score }}</td><td>{{ a.acertos }}/{{ a.total }}</td><td>{% if a.passed %}<span class="badge ok">Aprovado</span>{% else %}<span class="badge warn">Registrado</span>{% endif %}</td></tr>{% endfor %}</tbody></table></div><div class="actions">
<a class="btn primary" href="{{ url_for('admin_edit_user', user_id=stu.id) }}">Editar dados e senha</a>
<a class="btn" href="{{ url_for('admin') }}">Voltar</a>
{% if stu.role!="admin" and not stu.approved %}
<form method="post" action="{{ url_for('admin_approve_user', user_id=stu.id) }}" style="display:inline;"><button class="btn primary" type="submit">Aprovar cadastro</button></form>
{% endif %}
{% if stu.id != current_user_id %}
<form method="post" action="{{ url_for('admin_delete_user', user_id=stu.id) }}" style="display:inline;" onsubmit="return confirm('Excluir esta conta e todo o histórico dela?');">
<button class="btn danger" type="submit">Excluir conta</button>
</form>
{% endif %}
</div></section></main>''',stu=stu,st=st,att=att,current_user_id=user()["id"])
    return page("Aluno",body)

@app.route("/alterar-senha", methods=["GET","POST"])
def change_password():
    g=guard()
    if g: return g
    u=user()
    if request.method=="POST":
        current=request.form.get("current_password","")
        new=request.form.get("new_password","")
        confirm=request.form.get("confirm_password","")
        if not check_password_hash(u["password_hash"], current):
            flash("Senha atual incorreta.")
            return redirect(url_for("change_password"))
        if len(new) < 4:
            flash("A nova senha precisa ter pelo menos 4 caracteres.")
            return redirect(url_for("change_password"))
        if new != confirm:
            flash("A confirmação não confere com a nova senha.")
            return redirect(url_for("change_password"))
        c=db(); c.execute("UPDATE users SET password_hash=? WHERE id=?", (generate_password_hash(new), u["id"])); c.commit(); c.close()
        flash("Senha alterada com sucesso.")
        return redirect(url_for("admin") if u["role"]=="admin" else url_for("dashboard"))
    body=render_template_string("""<section class="hero"><div class="eyebrow">Segurança do perfil</div><h1>Alterar senha</h1><p>Atualize sua senha de acesso ao aplicativo.</p></section><main class="container"><section class="panel">{% with messages=get_flashed_messages() %}{% for m in messages %}<div class="flash">{{ m }}</div>{% endfor %}{% endwith %}<form method="post"><div class="form"><div><label>Senha atual</label><input type="password" name="current_password" required></div><div><label>Nova senha</label><input type="password" name="new_password" required></div><div><label>Confirmar nova senha</label><input type="password" name="confirm_password" required></div></div><div class="actions"><button class="btn primary" type="submit">Salvar nova senha</button><a class="btn" href="{{ url_for('dashboard') }}">Cancelar</a></div></form></section></main>""")
    return page("Alterar senha", body)

@app.route("/admin/aluno/<int:user_id>/editar", methods=["GET","POST"])
def admin_edit_user(user_id):
    g=admin_guard()
    if g: return g
    c=db(); stu=c.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone(); c.close()
    if not stu: abort(404)
    if request.method=="POST":
        username=request.form.get("username","").strip()
        name=request.form.get("name","").strip()
        email=request.form.get("email","").strip()
        school=request.form.get("school","").strip()
        turma=request.form.get("turma","").strip()
        role=request.form.get("role","student")
        approved = 1 if request.form.get("approved")=="1" or role=="admin" else 0
        new_password=request.form.get("new_password","").strip()
        if not username or not name:
            flash("Nome e login são obrigatórios.")
            return redirect(url_for("admin_edit_user", user_id=user_id))
        c=db()
        try:
            old = c.execute("SELECT approved FROM users WHERE id=?", (user_id,)).fetchone()
            now = datetime.now().isoformat(timespec="seconds")
            if approved and old and not old["approved"]:
                c.execute("UPDATE users SET username=?, name=?, email=?, school=?, turma=?, role=?, approved=?, approved_by=?, approved_at=? WHERE id=?", (username, name, email, school, turma, role, approved, user()["id"], now, user_id))
            else:
                c.execute("UPDATE users SET username=?, name=?, email=?, school=?, turma=?, role=?, approved=? WHERE id=?", (username, name, email, school, turma, role, approved, user_id))
            if new_password:
                c.execute("UPDATE users SET password_hash=? WHERE id=?", (generate_password_hash(new_password), user_id))
            c.commit(); flash("Dados do usuário atualizados.")
            return redirect(url_for("admin_student", user_id=user_id))
        except sqlite3.IntegrityError:
            flash("Esse login já está em uso por outro usuário.")
        finally:
            c.close()
    body=render_template_string("""<section class="hero"><div class="eyebrow">Administração de usuário</div><h1>Editar dados do usuário</h1><p>Atualize cadastro, login, perfil, status de aprovação e senha. Deixe a senha em branco para manter a atual.</p></section><main class="container"><section class="panel">{% with messages=get_flashed_messages() %}{% for m in messages %}<div class="flash">{{ m }}</div>{% endfor %}{% endwith %}<form method="post"><div class="form"><div><label>Nome completo</label><input name="name" value="{{ stu.name }}" required></div><div><label>Login</label><input name="username" value="{{ stu.username }}" required></div><div><label>E-mail</label><input type="email" name="email" value="{{ stu.email }}"></div><div><label>Escola</label><input name="school" value="{{ stu.school }}"></div><div><label>Turma</label><input name="turma" value="{{ stu.turma }}"></div><div><label>Perfil</label><select name="role"><option value="student" {% if stu.role=='student' %}selected{% endif %}>Aluno</option><option value="admin" {% if stu.role=='admin' %}selected{% endif %}>Administrador</option></select></div><div><label>Status de aprovação</label><select name="approved"><option value="1" {% if stu.approved or stu.role=='admin' %}selected{% endif %}>Aprovado</option><option value="0" {% if not stu.approved and stu.role!='admin' %}selected{% endif %}>Pendente</option></select></div><div><label>Nova senha opcional</label><input type="password" name="new_password" placeholder="Preencha apenas se quiser trocar a senha"></div></div><div class="actions"><button class="btn primary" type="submit">Salvar alterações</button><a class="btn" href="{{ url_for('admin_student', user_id=stu.id) }}">Cancelar</a></div></form></section></main>""", stu=stu)
    return page("Editar aluno", body)


@app.route("/solicitar-exclusao", methods=["GET","POST"])
def request_account_deletion():
    g = guard()
    if g: return g
    u = user()
    if u["role"] == "admin":
        flash("Administradores podem gerenciar contas pelo painel administrativo.")
        return redirect(url_for("admin"))

    c = db()
    existing = c.execute(
        "SELECT * FROM delete_requests WHERE user_id=? AND status='pending' ORDER BY id DESC LIMIT 1",
        (u["id"],)
    ).fetchone()

    if request.method == "POST":
        reason = request.form.get("reason","").strip()
        if existing:
            flash("Você já possui uma solicitação de exclusão pendente.")
            c.close()
            return redirect(url_for("dashboard"))
        c.execute(
            "INSERT INTO delete_requests(user_id, reason, status, created_at, handled_at) VALUES(?,?,?,?,?)",
            (u["id"], reason, "pending", datetime.now().isoformat(timespec="seconds"), "")
        )
        c.commit()
        c.close()
        flash("Solicitação de exclusão enviada ao administrador.")
        return redirect(url_for("dashboard"))

    c.close()
    body = render_template_string('''<section class="hero"><div class="eyebrow">Conta do aluno</div><h1>Solicitar exclusão da conta</h1><p>Envie uma solicitação ao administrador. Sua conta não será excluída automaticamente; o administrador analisará e poderá excluir pelo painel.</p></section>
    <main class="container">
    <section class="panel">{% with m=get_flashed_messages() %}{% for x in m %}<div class="flash">{{ x }}</div>{% endfor %}{% endwith %}
    {% if existing %}
        <div class="box"><h3>Solicitação pendente</h3><p>Você já solicitou a exclusão da sua conta em {{ existing.created_at }}.</p><p><strong>Motivo informado:</strong> {{ existing.reason or "Não informado" }}</p><div class="actions"><a class="btn" href="{{ url_for('dashboard') }}">Voltar</a></div></div>
    {% else %}
        <form method="post"><div class="form"><div class="full"><label>Motivo da solicitação</label><textarea name="reason" placeholder="Opcional: informe o motivo da exclusão da conta."></textarea></div></div><div class="actions"><button class="btn danger" type="submit" onclick="return confirm('Enviar solicitação de exclusão ao administrador?');">Enviar solicitação</button><a class="btn" href="{{ url_for('dashboard') }}">Cancelar</a></div></form>
    {% endif %}
    </section></main>''', existing=existing)
    return page("Solicitar exclusão", body)


@app.route("/admin/aprovacoes")
def admin_approvals():
    g = admin_guard()
    if g: return g
    pending = pending_approval_users()
    body = render_template_string("""<section class="hero"><div class="eyebrow">Admin</div><h1>Aprovação de novos cadastros</h1><p>Todo novo aluno precisa ser aprovado por pelo menos um administrador antes de acessar o aplicativo.</p></section>
    <main class="container"><section class="panel">{% with m=get_flashed_messages() %}{% for x in m %}<div class="flash">{{ x }}</div>{% endfor %}{% endwith %}
    <div class="title"><div><h2>Cadastros pendentes</h2><span class="hint">Aprovar libera o login do aluno. Excluir remove o cadastro pendente.</span></div><a class="btn" href="{{ url_for('admin') }}">Voltar ao admin</a></div>
    <div class="table-wrap"><table class="table"><thead><tr><th>Nome</th><th>Login</th><th>E-mail</th><th>Turma</th><th>Escola</th><th>Data do cadastro</th><th>Ação</th></tr></thead><tbody>
    {% for u in pending %}
    <tr><td><strong>{{ u.name }}</strong></td><td>{{ u.username }}</td><td>{{ u.email or "—" }}</td><td>{{ u.turma or "—" }}</td><td>{{ u.school or "—" }}</td><td>{{ u.created_at }}</td><td>
    <form method="post" action="{{ url_for('admin_approve_user', user_id=u.id) }}" style="display:inline;"><button class="btn primary" type="submit">Aprovar</button></form>
    <form method="post" action="{{ url_for('admin_delete_user', user_id=u.id) }}" style="display:inline;" onsubmit="return confirm('Excluir este cadastro pendente?');"><button class="btn danger" type="submit">Excluir</button></form>
    </td></tr>
    {% endfor %}
    {% if not pending %}<tr><td colspan="7">Não há cadastros pendentes.</td></tr>{% endif %}
    </tbody></table></div></section></main>""", pending=pending)
    return page("Aprovações", body)

@app.route("/admin/usuario/<int:user_id>/aprovar", methods=["POST"])
def admin_approve_user(user_id):
    g = admin_guard()
    if g: return g
    c = db()
    target = c.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()
    if not target:
        c.close()
        flash("Usuário não encontrado.")
        return redirect(url_for("admin"))
    now = datetime.now().isoformat(timespec="seconds")
    c.execute("UPDATE users SET approved=1, approved_by=?, approved_at=? WHERE id=?", (user()["id"], now, user_id))
    c.commit()
    c.close()
    flash(f"Cadastro de {target['name']} aprovado com sucesso.")
    return redirect(request.referrer or url_for("admin_approvals"))

@app.route("/admin/solicitacoes-exclusao")
def admin_delete_requests():
    g = admin_guard()
    if g: return g
    requests = pending_delete_requests()
    body = render_template_string('''<section class="hero"><div class="eyebrow">Admin</div><h1>Solicitações de exclusão</h1><p>Veja solicitações feitas por alunos. O administrador também pode excluir contas diretamente, sem solicitação prévia, pela lista de usuários.</p></section>
    <main class="container">
    <section class="panel">{% with m=get_flashed_messages() %}{% for x in m %}<div class="flash">{{ x }}</div>{% endfor %}{% endwith %}
    <div class="title"><div><h2>Solicitações pendentes</h2><span class="hint">Excluir uma conta remove cadastro, tentativas, progresso e solicitações vinculadas.</span></div><a class="btn" href="{{ url_for('admin') }}">Voltar ao admin</a></div>
    <div class="table-wrap"><table class="table"><thead><tr><th>Aluno</th><th>Login</th><th>Turma</th><th>Escola</th><th>Data</th><th>Motivo</th><th>Ação</th></tr></thead><tbody>
    {% for r in requests %}
    <tr><td><strong>{{ r.name }}</strong></td><td>{{ r.username }}</td><td>{{ r.turma or "—" }}</td><td>{{ r.school or "—" }}</td><td>{{ r.created_at }}</td><td>{{ r.reason or "Não informado" }}</td><td>
    <form method="post" action="{{ url_for('admin_delete_user', user_id=r.user_id) }}" style="display:inline;" onsubmit="return confirm('Excluir esta conta e todo o histórico dela?');"><button class="btn danger" type="submit">Excluir conta</button></form>
    <form method="post" action="{{ url_for('admin_reject_delete_request', request_id=r.id) }}" style="display:inline;"><button class="btn" type="submit">Rejeitar solicitação</button></form>
    </td></tr>
    {% endfor %}
    {% if not requests %}<tr><td colspan="7">Não há solicitações pendentes.</td></tr>{% endif %}
    </tbody></table></div></section></main>''', requests=requests)
    return page("Solicitações", body)

@app.route("/admin/solicitacao/<int:request_id>/rejeitar", methods=["POST"])
def admin_reject_delete_request(request_id):
    g = admin_guard()
    if g: return g
    c = db()
    c.execute("UPDATE delete_requests SET status='rejected', handled_at=? WHERE id=?", (datetime.now().isoformat(timespec="seconds"), request_id))
    c.commit()
    c.close()
    flash("Solicitação rejeitada.")
    return redirect(url_for("admin_delete_requests"))

@app.route("/admin/usuario/<int:user_id>/excluir", methods=["POST"])
def admin_delete_user(user_id):
    g = admin_guard()
    if g: return g
    current = user()
    if current["id"] == user_id:
        flash("Por segurança, o administrador logado não pode excluir a própria conta enquanto está conectado.")
        return redirect(url_for("admin"))
    c = db()
    target = c.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()
    c.close()
    if not target:
        flash("Usuário não encontrado.")
        return redirect(url_for("admin"))
    delete_user_data(user_id)
    flash(f"Conta de {target['name']} excluída com sucesso.")
    return redirect(url_for("admin"))

if __name__=="__main__":
    app.run(debug=True)
