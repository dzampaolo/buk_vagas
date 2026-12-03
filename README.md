# Alerta de vagas – Eleven Barbershop (Filipe Azevedo)

De 5 em 5 minutos, o GitHub Actions vê os horários livres para "Corte degrade ou simples"
com o Filipe Azevedo em dezembro. Quando aparece uma vaga nova, recebes uma mensagem no Telegram.

## 1. Criar o bot do Telegram
1. No Telegram, abre o **@BotFather** e envia `/newbot`. Escolhe um nome qualquer.
2. Guarda o **token** que ele te dá (algo como `123456:ABC-...`).
3. Abre o teu bot novo e carrega em **Start** (ou envia-lhe "olá").
4. No browser, abre `https://api.telegram.org/bot<TOKEN>/getUpdates`. Procura `"chat":{"id":123456789` e guarda esse número: é o **chat id**.

## 2. Pôr isto no GitHub
1. Cria um repositório novo, de preferência **público** (os minutos do Actions são ilimitados; num privado gastavas os 2000 min/mês grátis em poucos dias).
   O token não fica visível no código, porque vai para os *Secrets*.
2. Envia estes ficheiros para o repositório (`check.py`, `README.md` e `.github/workflows/vagas.yml`).
3. No repositório: **Settings → Secrets and variables → Actions → New repository secret**:
   - `TELEGRAM_BOT_TOKEN` = o token do passo 1
   - `TELEGRAM_CHAT_ID` = o chat id do passo 1
4. Vai a **Actions**, ativa os workflows se pedir, abre "Verificar vagas BUK" e carrega em **Run workflow** para testar.

## Mudar a configuração
- **Meses**: em `.github/workflows/vagas.yml`, muda `MONTHS: "2026-12"` (ex.: `"2026-12,2027-01"`).
- **Barbeiro/serviço**: no topo de `check.py` (`PROVIDER_ID`, `SERVICE_ID`).
- **Parar**: Actions → "Verificar vagas BUK" → `...` → **Disable workflow**.

Só recebes alerta quando surge uma vaga que **não existia** na verificação anterior, por isso não há spam.
A marcação continuas a fazê-la tu no site.
