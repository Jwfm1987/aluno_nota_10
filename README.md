# App 7º Ano BNCC — Estudos, Simulados e Administração

Aplicativo web em Python/Flask para estudo do 7º ano, separado por matérias, com aulas semanais, textos, ilustrações, links para YouTube, simulados e acompanhamento.

## Recursos
- Cadastro inicial do aluno com login e senha.
- Login do aluno e perfil administrador.
- Painel de acompanhamento geral do aluno.
- Painel administrativo com visão geral e detalhada dos alunos.
- 8 matérias: Língua Portuguesa, Matemática, Ciências, História, Geografia, Língua Inglesa, Arte e Educação Física.
- 8 aulas semanais por matéria.
- Cada aula possui texto, ilustração, 2 links direcionados ao YouTube e simulado.
- Cada aula gera banco de 200 questões e sorteia 30 por tentativa.
- Nota e gabarito comentado ao final.
- A cada 4 aulas há uma prova de bloco.
- Nota mínima 9,0 na prova de bloco para liberar o próximo conjunto de aulas.
- Dados salvos em SQLite: data/app.db.

## Login administrador
Usuário: admin
Senha: admin123

## Como rodar
```bash
pip install -r requirements.txt
python app.py
```

Depois acesse:
```text
http://127.0.0.1:5000
```

## Publicação
Build command:
```bash
pip install -r requirements.txt
```
Start command:
```bash
gunicorn app:app
```


## Correção incluída

Corrigido o problema em que os links de cadastro/login apareciam no navegador como `{{ url_for('register') }}` em vez de abrir a rota correta.


## Versão 2

Inclui material de leitura mais detalhado por aula, alinhamento das alternativas dos simulados à esquerda, alteração de senha para todos os perfis e edição de dados/senhas pelo administrador.

## Atualização v3

- O painel de administrador agora lista alunos e administradores.
- O cadastro do administrador também pode ser editado.
- Administrador pode alterar dados e senha de qualquer usuário, inclusive outro administrador.
- A tela de login exibe os usuários cadastrados em ordem alfabética.
- A tela de login e o painel admin possuem campo de pesquisa por nome/login.
- A lista administrativa também é exibida em ordem alfabética.

## Atualização v4

- A lista de usuários da tela de entrada ficou interativa.
- Ao clicar em um usuário, o login é preenchido automaticamente.
- Após selecionar o usuário, o cursor vai para o campo de senha.
- O aplicativo não exibe senhas por segurança; o administrador pode redefinir senhas pelo painel admin.

## Atualização v5

- Alunos agora podem solicitar ao administrador a exclusão da conta.
- Administrador possui uma página de solicitações de exclusão.
- Administrador pode rejeitar solicitação de exclusão.
- Administrador pode excluir contas diretamente, sem solicitação prévia.
- Ao excluir uma conta, também são removidos histórico de tentativas, progresso de aulas, progresso de blocos e solicitações vinculadas.
- Por segurança, o administrador logado não exclui a própria conta enquanto está conectado.

## Atualização v6

- Todo novo cadastro de aluno fica pendente.
- Novo aluno só consegue entrar após aprovação por pelo menos um administrador.
- Tela de login informa quando o cadastro está pendente.
- Painel admin mostra contador de cadastros pendentes.
- Nova página Admin > Aprovações para aprovar novos cadastros.
- Administrador pode aprovar cadastro pela lista geral, pelo detalhe do usuário ou pela página de aprovações.
- Administrador pode alterar manualmente o status de aprovação na edição do usuário.
- Bancos de dados antigos são atualizados automaticamente com os campos de aprovação.

## Atualização v7

- Campos de senha agora possuem botão de olho para mostrar/ocultar a senha.
- O recurso funciona no login, cadastro, alteração de senha e edição de usuários pelo administrador.
- O botão não salva nem revela senhas antigas; apenas permite visualizar o que está sendo digitado no campo atual.

## Atualização v8

- Botão de olho dos campos de senha substituído por ícones SVG no padrão usado pela maioria dos sites.
- Material de leitura das aulas reescrito em formato mais próximo de livro didático.
- Cada aula agora vai direto ao assunto, com introdução, tópicos principais, desenvolvimento, exemplo e resumo.
- O texto deixou de focar em metodologia de estudo e passou a explicar o conteúdo específico da aula.
