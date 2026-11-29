# Loja de Veículos (Showroom White-Label)

Site de vitrine de veículos seminovos feito com Django: catálogo com fotos, busca, página de cada veículo e contato direto pelo WhatsApp. Nome, cores e textos são configuráveis por cliente.

> Projeto em desenvolvimento.

## Funcionalidades

- Home com carrossel de destaques
- Estoque com busca por modelo e filtro por marca
- Página do veículo com galeria, ficha técnica e situação (disponível, reservado, vendido)
- Formulário de interesse que registra o lead e abre o WhatsApp com mensagem pronta
- Painel administrativo para cadastrar veículos, fotos e acompanhar leads

## Tecnologias

Python 3.13, Django 5.2, SQLite (desenvolvimento), Tailwind CSS e python-dotenv.

## Como rodar localmente (Windows, PowerShell)

```powershell
git clone [https://github.com/DiegoSouzaTech/loja-veiculos.git](https://github.com/DiegoSouzaTech/loja-veiculos.git)
cd loja-veiculos
py -3.13 -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```
