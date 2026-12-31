# Configuração opcional de VPS

Este projeto genérico serve `public/` e verifica sua VPS opcional em `/oracle-health`.
A prévia local não exige conta nem serviço pago. A disponibilidade de VPS, domínio e hospedagem
depende dos limites atuais de cada provedor. Não habilite recursos pagos sem verificar os preços.

1. Siga o [guia completo de VPS e túnel](https://github.com/mdmarinato/freeforge/blob/main/guides/stack.md).
2. Execute `python3 setup_stack.py` e escolha 2 para testar e configurar seu próprio túnel HTTPS.
3. Consulte o [guia de manutenção](https://github.com/mdmarinato/freeforge/blob/main/guides/maintenance-access.md).
4. Execute `npx wrangler@4.177.0 deploy --dry-run` antes de seguir as etapas de publicação do guia.
5. Verifique o Worker publicado na opção 3. Mantenha os tokens fora do projeto.

[Licença MIT](../LICENSE)
