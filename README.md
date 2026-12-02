# API do Cardápio do Coringão

Trabalho final de Programação para Internet (UENP – Campus Luiz Meneghel).

**Tema:** sistema de cardápio de um restaurante temático do **Sport Club Corinthians Paulista**.
A API cadastra os pratos do cardápio (entradas, pratos principais, sobremesas e bebidas) e a
página inicial consome essa API com `fetch`, permitindo listar, cadastrar, marcar um prato como
esgotado, alterar o preço e excluir, tudo sem recarregar a página.

Feito apenas com Django (sem Django REST Framework), seguindo a apostila
"Criando e consumindo uma API com Django".

## Como rodar

Requer Python 3.12 ou mais recente.

1. `python -m venv venv`
2. `venv\Scripts\activate` (Linux/macOS: `source venv/bin/activate`)
3. `pip install -r requirements.txt`
4. `python manage.py migrate`
5. `python manage.py runserver`

Depois acesse:

- Página do cardápio: http://127.0.0.1:8000/
- API: http://127.0.0.1:8000/api/pratos/
- Admin: http://127.0.0.1:8000/admin/

## Admin

Usuário: `admin`
Senha: `timao1910`

## Dados de teste

Usei a opção de **enviar o banco `db.sqlite3`** para o repositório. Ele já vem com o usuário
admin acima e 9 pratos cadastrados (um deles, "Picanha Alvinegra 1910", marcado como esgotado).

## Model `Prato`

| Campo        | Tipo                         | Obrigatório no POST |
|--------------|------------------------------|---------------------|
| `nome`       | texto (`CharField`)          | sim                 |
| `descricao`  | texto (`CharField`)          | não                 |
| `categoria`  | texto com opções (`CharField`): Entrada, Prato principal, Sobremesa, Bebida | sim |
| `preco`      | número decimal (`DecimalField`) | sim              |
| `disponivel` | verdadeiro/falso (`BooleanField`, padrão `true`) | não |

Exemplo de prato em JSON:

```json
{
  "id": 3,
  "nome": "Parmegiana do Timão",
  "descricao": "Filé à parmegiana com arroz e fritas. Serve 2 fiéis.",
  "categoria": "Prato principal",
  "preco": 79.9,
  "disponivel": true
}
```

## Rotas da API

| Método | URL               | Descrição                    | Respostas     |
|--------|-------------------|------------------------------|---------------|
| GET    | /api/pratos/      | Lista os pratos do cardápio  | 200           |
| POST   | /api/pratos/      | Cadastra um prato            | 201, 400      |
| GET    | /api/pratos/<id>/ | Busca um prato               | 200, 404      |
| PUT    | /api/pratos/<id>/ | Altera um prato              | 200, 400, 404 |
| DELETE | /api/pratos/<id>/ | Exclui um prato              | 204, 404      |

Outros métodos nessas URLs devolvem **405**. Todas as respostas são em JSON (`JsonResponse`),
exceto o DELETE, que devolve 204 sem conteúdo.

Validações que devolvem **400** com `{"erro": "..."}`:

- JSON inválido no corpo da requisição;
- `nome`, `categoria` ou `preco` faltando no POST (ex.: `"O campo nome é obrigatório."`);
- `categoria` fora das opções;
- `preco` que não é número, é negativo ou passa de 99999.99;
- `nome` ou `descricao` que não é texto ou passa do tamanho máximo (100 e 255 caracteres);
- `disponivel` que não é `true`/`false`.

## Testando pelo console do navegador

Abra http://127.0.0.1:8000/api/pratos/, aperte F12 e, na aba Console:

```js
// POST
const r = await fetch("/api/pratos/", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ nome: "Coxinha do Corinthians", categoria: "Entrada", preco: 15.5 })
});
console.log(r.status, await r.json());

// PUT (troque o 10 pelo id criado)
await fetch("/api/pratos/10/", {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ disponivel: false })
});

// DELETE
await fetch("/api/pratos/10/", { method: "DELETE" });
```

## Testes automatizados

```
python manage.py test cardapio
```

## Estrutura

```
config/                     configurações do projeto (settings, urls)
cardapio/
    models.py               model Prato
    admin.py                registro do Prato no admin
    views.py                rotas da API e view da página
    urls.py                 rotas do app
    tests.py                testes das rotas e códigos de status
    templates/cardapio/
        index.html          página que consome a API com fetch
public/
    css/estilo.css          estilo da página
    img/                    escudo, banner, foto e favicon
db.sqlite3                  banco com os dados de teste
requirements.txt
```
