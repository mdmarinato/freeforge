# Plano de implementação do FreeForge

## Escopo e decisões de partida

O repositório central reúne painel, gerador, templates, scripts e documentação. Cada aplicação gerada terá seu próprio repositório, configuração e histórico. Adotamos FreeForge como nome de trabalho, CLI como primeira interface e HTML, Astro e Vite como catálogo inicial. Um painel web local e a ampliação do catálogo são decisões futuras.

Priorize planos gratuitos, baixo consumo de CPU, memória e disco, versionamento pelo Git e automação das tarefas repetidas. Mantenha o formato do projeto independente do fornecedor. A queda da VPS deve preservar o funcionamento dos sites estáticos.

## Componentes e contratos

- **Painel local.** A entrada é `python painel.py`. Separe em `core/` o gerenciamento de projetos, configuração, Git, GitHub, deploy, Cloudflare e Oracle. Prefira biblioteca padrão, subprocessos, TOML e chamadas HTTP pontuais. Justifique cada dependência externa. Python é requisito do painel. A tecnologia de execução de cada aplicação vem do template.
- **Gerador.** Em `generator/`, separe motor, registro de tecnologias e templates independentes. Cada entrada declara arquivos, dependências, build, saída e estratégia de publicação. O motor recebe tecnologia, nome, descrição e configurações e gera uma árvore editável. O catálogo poderá receber React, Vue e Svelte para Pages e Python, Rust e Docker para VPS. Use Rust em ferramentas auxiliares quando houver ganho mensurável.
- **Publicação.** Em `deploy/`, separe adaptadores Cloudflare e Oracle. Git guarda o histórico, GitHub Actions executa build e deploy após o push, e o painel consulta o resultado. Pages serve conteúdo estático. DNS, HTTPS, proxy e cache ficam na integração Cloudflare. A integração Oracle usa SSH para administrar aplicativos dinâmicos e Docker para isolá-los.
- **Arquivos compartilhados.** Reserve `locales/pt_BR.json` e `locales/en_US.json` para traduções, `config/config.example.toml` para configuração de exemplo, `tests/` para testes, `docs/` para guias e `scripts/` para automação. Declare dependências Python em `requirements.txt` quando surgirem.

O menu completo previsto cobre criar, listar, editar, publicar ou atualizar projetos, reiniciar aplicação, consultar estado do servidor, fazer backup e restauração, gerenciar domínios, abrir o painel do servidor, gerenciar GitHub, configurar infraestrutura e sair. Disponibilize cada operação quando sua implementação estiver validada. A escolha inicial de idioma vale para menus, perguntas, erros, instruções, templates, documentação e mensagens de deploy.

## Fases e critérios de aceite

Os números são marcos propostos. É possível agrupar entregas e saltar versões intermediárias. Revise cada item antes de declarar o marco concluído.

| Marco | Entrega | Como verificar |
| --- | --- | --- |
| 0.0.1-beta (implementada) | Estrutura e CLI bilíngue | Em uma configuração nova, abrir o painel, selecionar cada idioma, provocar uma entrada inválida e sair. Reabrir e confirmar a preferência salva. |
| 0.1.0-beta.1 | Motor e registro declarativo | Registrar um template de teste e gerar sua árvore com o nome informado. Repetir sobre pasta ocupada e verificar que os arquivos existentes foram preservados. |
| 0.2.0-beta.1 | HTML/CSS/JS, Astro e Vite | Gerar um projeto por template, executar os builds aplicáveis e abrir cada página com seus recursos estáticos. |
| 0.3.0-beta.1 | Git e GitHub por projeto | Criar um repositório de teste pelo painel, enviar um commit, clonar em outra pasta e conferir o conteúdo. Exercitar falha de autenticação. |
| 0.4.0-beta.1 | Publicação em Pages | Enviar uma alteração com o painel fechado, acompanhar a Action e conferir a alteração na URL HTTPS. Fazer um build falhar e conferir o erro registrado. |
| 0.5.0-beta.1 | Domínios | Vincular um subdomínio de teste autorizado, verificar DNS e certificado e remover o vínculo. |
| 0.6.0-beta.1 | Administração Oracle por SSH | Consultar a VPS e seus recursos. Interromper a conexão e conferir a mensagem de erro e a disponibilidade do site estático. |
| 0.7.0-beta.1 | Deploy dinâmico em Docker | Publicar uma aplicação de exemplo, verificar resposta, reiniciar pelo painel e confirmar a recuperação. |
| 0.8.0-beta.1 | Backup, logs e rollback | Restaurar dados em um destino limpo, comparar o conteúdo, reverter uma atualização e localizar o resultado no histórico. |
| 1.0.0-rc.1 | Testes, guias e otimização | Partir de um clone limpo, seguir os guias nos dois idiomas e repetir os fluxos estático e dinâmico. Registrar consumo, limites conhecidos e regressões. |
| 1.0.0 | Release oficial | Revisar as evidências dos marcos, corrigir bloqueios, repetir os testes afetados e publicar a tag e as notas correspondentes ao commit validado. |

## Custos, credenciais e recuperação

Confira cotas vigentes de builds, tráfego, armazenamento e bancos antes de escolher um serviço. Registre consumo por projeto e evite builds repetidos. A referência histórica da Oracle Ampere A1 de até 4 OCPUs e 24 GB agregados depende de região, elegibilidade e disponibilidade. Instâncias ociosas podem ser recuperadas. Considere registro e renovação do domínio como custo separado.

Guarde credenciais locais fora do Git e exclua arquivos .env do versionamento. Use segredos protegidos na automação, tokens com permissões mínimas e SSH para administração. Registre versão, destino e resultado de cada deploy sem expor credenciais. Valide a aplicação após publicar. Use o Git para recuperar código e backups externos à VPS para restaurar dados e configuração.

## Revisão de cada entrega

1. Leia o plano inteiro, confira o estado do repositório e selecione a próxima entrega pendente.
2. Implemente uma fase funcional por vez. Registre o motivo e o impacto de mudanças de arquitetura.
3. Teste cada módulo e execute o critério de aceite da fase. Registre commit, ambiente, resultado observado e pendências. Identifique explicitamente qualquer integração testada apenas com simulação.
4. Revise a paridade dos idiomas, os exemplos e os guias. Atualize o estágio no README quando houver uma entrega utilizável.
5. Ao preparar uma release, associe cada item aceito à sua evidência e descreva nas notas o que mudou desde a versão publicada anterior.
