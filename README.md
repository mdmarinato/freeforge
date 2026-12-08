# FreeForge

O FreeForge é um projeto de kit leve para criar, versionar e publicar sites e aplicações usando serviços com planos gratuitos. A proposta é instalar um painel local uma vez e gerenciar vários projetos independentes pelo Git.

## v0.0.1-beta

Execute `python3 painel.py` na raiz do projeto. Na primeira abertura, escolha o idioma. Use 1 para alterar sua preferência e 0 para sair. O painel usa apenas a biblioteca padrão do Python 3.

Run `python3 painel.py` from the project directory. Pick your language on first launch. Enter 1 to change it or 0 to exit. Your choice is saved for the next session.

## Como será o uso

1. Abrir o painel Python e escolher português do Brasil ou inglês.
2. Escolher um template, informar nome e descrição e revisar o destino de publicação.
3. Gerar o projeto em uma pasta própria, editar os arquivos e enviar o código ao repositório GitHub do projeto.
4. Acompanhar o deploy iniciado pelo GitHub Actions. Um site estático irá para Cloudflare Pages. Aplicações que precisam de processo persistente poderão usar Docker em uma VPS Oracle.
5. Verificar a publicação e consultar o histórico para atualizar ou recuperar uma versão. O deploy continuará funcionando com o painel fechado.

## Desenvolvimento

O próximo marco é o gerador declarativo. O plano reúne as responsabilidades de cada componente, os limites dos serviços gratuitos e os testes de aceitação de cada entrega até a versão oficial. [Instruções e roteiro de implementação](IMPLEMENTATION_PLAN.md)
