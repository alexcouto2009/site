# Ligar o Instagram ao site

A página `instagram.html` mostra as últimas 12 publicações do @couto.por.
Uma GitHub Action (`.github/workflows/instagram.yml`) vai buscá-las de 6 em 6 horas e guarda-as em `instagram.json` e na pasta `ig/`.
Enquanto não estiver ligada, a página mostra apenas o perfil e um botão para o Instagram.

## Configurar (uma vez, ~15 min)

1. **Conta profissional.** No Instagram: Definições → Tipo de conta e ferramentas → Mudar para conta profissional (Criador). É grátis.
2. **App da Meta.** Em https://developers.facebook.com/apps cria uma app do tipo "Empresa" e adiciona o produto **Instagram** → "API setup with Instagram login".
3. **Gerar o token.** Na secção "Generate access tokens", adiciona a conta @couto.por e carrega em "Generate token". Copia o token (é de longa duração, 60 dias).
4. **Guardar no GitHub.** No repositório: Settings → Secrets and variables → Actions → New repository secret
   - Name: `IG_TOKEN`
   - Secret: o token copiado
5. **Testar.** Separador Actions → "Atualizar Instagram" → Run workflow. Ao fim de ~1 minuto, a página já mostra as publicações.

A Action renova o token sempre que corre, por isso não deve expirar. Se um dia a página deixar de atualizar, gera um token novo (passo 3) e substitui o segredo (passo 4).
