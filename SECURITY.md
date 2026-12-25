# Segurança e dados públicos

Este repositório é uma demonstração com dados fictícios.

- Credenciais ficam em variáveis de ambiente. O arquivo `.env` nunca entra no Git.
- Exemplos e exportações usam apenas os dados fictícios deste repositório.
- `python scripts/check_publication.py` procura segredos e endereços internos antes de cada envio. Ele ajuda, mas não
  substitui a revisão de uma pessoa.
- Se um segredo for publicado, revogue-o primeiro e depois limpe o histórico.

Para relatar uma falha, não anexe credenciais nem dados pessoais. Se o assunto for sensível, use o canal privado de
segurança do GitHub.
