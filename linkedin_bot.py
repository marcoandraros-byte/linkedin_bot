import os
import time
import random
import pandas as pd
import warnings
warnings.filterwarnings('ignore')
from google import genai
from google.genai import types
from playwright.sync_api import sync_playwright
import json

# ==========================================
# CONFIGURAÇÕES INICIAIS
# ==========================================
EMAIL = "marco.rosa@profittoinvestimentos.com.br"
SENHA = "Enzoviado1!"
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "AIzaSyAGKlR23WtulGQTo5m_FL6E3U0mnUy_SpM")
client = genai.Client(api_key=GEMINI_API_KEY)
MODEL = "gemini-2.5-flash"  # Gratuito, rápido e confirmado ativo na sua chave

PERFIL_USUARIO = """
Análise Estratégica de Perfil: Marco Antônio de Andrade da Rosa

EXECUTIVE SUMMARY:
High-performance Financial Strategist and Civil Engineer (UFRGS / FGV) specialized in asset scaling,
quantitative risk modeling, and operational transformation through cutting-edge technology.
Proven track record of driving capital growth from R$ 170M to R$ 850M AUM within 4 years by pioneering
the convergence of automated financial infrastructure, systemic underwriting, and rigorous portfolio metrics.
Expert in leveraging AI-assisted software development and database integrations to internalize tech stacks,
slashing operational costs by 55% while maximizing revenue efficiency in high-stakes environments.

EXPERIENCE:
- Head of Special Situations & Portfolio Risk at Profitto Growth (Aug 2022–Present)
  * 500% AUM expansion (R$170M → R$850M)
  * Manages unit responsible for 70% of company total revenue
  * Built end-to-end automated data infrastructure using Python and LLMs
  * 55% reduction in operational software costs
  * Structured complex financial vehicles: CRI, FIP, renewable energy assets

- Board Advisor at Otim.ai (March 2025–Present)
  * Defines long-term vision, product roadmap, and automated system infrastructure
  * Drives AI disruption through automated workflows, advanced APIs, and ML integration

- Investment Advisor at Eurostock Investimentos (Feb 2020–Jul 2022)
  * Managed complex private portfolios for high-net-worth clients

- Infrastructure Project Analyst at Indigo Group (Feb 2019–Jan 2020)
  * Managed CAPEX/OPEX for contracts exceeding R$50 million

TECHNICAL SKILLS:
- Finance: Portfolio Risk Analytics, Underwriting, Capital Markets, CRI/FIP, Project Finance, ANCORD certified
- Tech: Python, SQL, MQL5, API Integrations, LLMs (Gemini/Claude), Git, Server Management (PM2/Hyonix)
- Languages: English (Fluent), Portuguese (Native)

EDUCATION:
- Postgraduate in Project Management – FGV, 2020
- Bachelor in Civil Engineering – UFRGS, 2017

LOCATION: Porto Alegre, Brazil. Open to remote work (Brazil and international).
RESTRICTIONS: Does NOT want purely operational/administrative analyst roles or retail investment advisor (AAI) positions.
"""

# Consultas e Locais de busca
TERMOS_BUSCA = [
    # Gestão de Risco e Portfólio (core da Profitto)
    "Head of Risk",
    "Portfolio Risk Manager",
    "Quantitative Analyst",
    # Expansão e Desenvolvimento Institucional (fit Tether/Hadron)
    "Expansion Manager Fintech",
    "Business Development Manager Financial",
    "Tokenization Manager",
    # Produto Técnico Financeiro (fit Tether TPM / Alpaca)
    "Technical Product Manager Finance",
    "FP&A Manager",
    "Financial Planning Analysis Manager",
    # Project Finance e Infraestrutura
    "Project Finance Manager",
    "Structured Finance Manager",
    # IA e Automação Aplicada
    "AI Strategy Finance",
    "AI Automation Financial Services",
    # Customer Strategy e Contas Institucionais
    "Customer Strategy Manager",
    "Account Manager Institutional Finance",
]

LOCAIS_BUSCA = [
    # Presencial no Sul/SP
    "Porto Alegre",
    "Santa Catarina",
    "São Paulo",
    # Remoto Brasil
    "Brazil",
    # Remoto Internacional (principais mercados)
    "United States",
    "United Kingdom",
    "Canada",
    "Remote",
]


def avaliar_vaga_com_gemini(titulo, empresa, local, descricao):
    """Envia a vaga e o perfil para o Gemini avaliar o Fit."""
    prompt = f"""
    Você é um Headhunter Sênior especialista em High Finance e Tecnologia Quantitativa.
    Abaixo está o perfil de um candidato altamente qualificado:

    [PERFIL DO CANDIDATO]
    {PERFIL_USUARIO}

    E aqui está a descrição de uma vaga que ele encontrou no LinkedIn:
    [VAGA]
    Título: {titulo}
    Empresa: {empresa}
    Local: {local}
    Descrição: {descricao}

    INSTRUÇÕES IMPORTANTES:
    1. Se a vaga for para "Assessor de Investimentos", "Agente Autônomo de Investimentos" ou similar
       focado em prospecção de varejo (SDR puro sem componente tech/quant), REJEITE (is_assessor = true).

    Forneça uma avaliação honesta e analítica. Responda ESTRITAMENTE em formato JSON:
    {{
        "is_assessor": false,
        "estimativa_salario": "Ex: R$ 15.000 a R$ 22.000/mês CLT ou USD 120k/ano",
        "fit_carreira": "Opinião sobre alinhamento com objetivos de carreira do candidato",
        "fit_tecnico": "Opinião sobre como as habilidades técnicas atendem aos requisitos da vaga",
        "fit_percentual": 75,
        "opiniao_geral": "Parágrafo resumindo se vale a pena aplicar ou não"
    }}
    """

    try:
        response = client.models.generate_content(
            model=MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.3,
                response_mime_type="application/json",
            )
        )
        avaliacao = json.loads(response.text)
        return avaliacao
    except Exception as e:
        print(f"Erro ao processar com Gemini: {e}")
        return None


def main():
    diretorio_script = os.path.dirname(os.path.abspath(__file__))
    checkpoint_file = os.path.join(diretorio_script, "checkpoint.json")
    output_file = os.path.join(diretorio_script, "vagas_avaliadas.xlsx")

    # ── Carregar progresso anterior se existir ──
    if os.path.exists(checkpoint_file):
        with open(checkpoint_file, "r", encoding="utf-8") as f:
            checkpoint = json.load(f)
        vagas_processadas = checkpoint.get("vagas", [])
        buscas_concluidas = set(checkpoint.get("buscas_concluidas", []))
        print(f"♻️  Retomando sessão anterior: {len(vagas_processadas)} vagas já salvas, {len(buscas_concluidas)} buscas já feitas.")
    else:
        vagas_processadas = []
        buscas_concluidas = set()
        print("🆕 Iniciando nova sessão.")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, slow_mo=random.randint(30, 80))
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        page = context.new_page()

        print("Acessando LinkedIn...")
        page.goto("https://www.linkedin.com/login")
        time.sleep(random.uniform(2, 4))

        print("\n=======================================================")
        print("🛑 AÇÃO NECESSÁRIA: FAÇA O LOGIN MANUALMENTE NO NAVEGADOR")
        print("=======================================================")
        print("Vá para a janela do Chrome que abriu e digite seu e-mail e senha.")
        print("Resolva qualquer Captcha se o LinkedIn pedir.")
        print("Quando estiver vendo o seu Feed, volte aqui.")
        input("\n👉 PRESSIONE 'ENTER' AQUI PARA O SCRIPT CONTINUAR A BUSCA... ")
        print("\nIniciando a varredura das vagas com a IA...\n")
        time.sleep(3)

        for termo in TERMOS_BUSCA:
            for local in LOCAIS_BUSCA:
                chave_busca = f"{termo}|{local}"

                # ── Pular buscas já concluídas ──
                if chave_busca in buscas_concluidas:
                    print(f"⏭️  Pulando (já feito): {termo} em {local}")
                    continue

                print(f"\nPesquisando: {termo} em {local}")
                search_url = f"https://www.linkedin.com/jobs/search/?keywords={termo}&location={local}"
                try:
                    page.goto(search_url, wait_until="domcontentloaded")
                except Exception:
                    time.sleep(3)
                    page.goto(search_url, wait_until="domcontentloaded")
                time.sleep(random.uniform(4, 6))

                vagas_cards = page.locator(".job-card-container").all()
                print(f"Encontradas {len(vagas_cards)} vagas na primeira página.")

                # Scroll humano antes de clicar
                page.mouse.wheel(0, random.randint(200, 500))
                time.sleep(random.uniform(0.5, 1.5))

                for i in range(min(3, len(vagas_cards))):
                    try:
                        vaga = vagas_cards[i]

                        # Hover antes de clicar
                        vaga.hover()
                        time.sleep(random.uniform(0.3, 0.9))
                        vaga.click()
                        time.sleep(random.uniform(2, 4))

                        # Extrair dados do card
                        titulo = vaga.locator("a.job-card-list__title, a.job-card-container__link, strong, h3").first.inner_text(timeout=5000)

                        try:
                            empresa = vaga.locator(".artdeco-entity-lockup__subtitle, .job-card-container__primary-description").first.inner_text(timeout=3000)
                        except:
                            empresa = "Empresa não identificada"

                        try:
                            local_vaga = vaga.locator(".job-card-container__metadata-item").first.inner_text(timeout=3000)
                        except:
                            local_vaga = "Local não informado"

                        # Expandir descrição
                        try:
                            ver_mais_btn = page.locator("button.jobs-description__footer-button, button[aria-label='Click to see more description']").first
                            ver_mais_btn.click(timeout=3000)
                        except:
                            pass

                        descricao = page.locator("#job-details, .jobs-description__content, .jobs-search__job-details--container").first.inner_text(timeout=5000)

                        print(f"  -> Avaliando: {titulo} na {empresa}")

                        avaliacao = avaliar_vaga_com_gemini(titulo, empresa, local_vaga, descricao)

                        if avaliacao:
                            if avaliacao.get("is_assessor", False):
                                print("     [REJEITADA] Vaga de Assessor detectada.")
                                continue

                            vagas_processadas.append({
                                "Título": titulo,
                                "Empresa": empresa,
                                "Local": local_vaga,
                                "Fit (%)": avaliacao.get("fit_percentual", 0),
                                "Estimativa Salário": avaliacao.get("estimativa_salario", ""),
                                "Fit Carreira": avaliacao.get("fit_carreira", ""),
                                "Fit Técnico": avaliacao.get("fit_tecnico", ""),
                                "Opinião Geral": avaliacao.get("opiniao_geral", ""),
                                "Link Pesquisa": search_url
                            })
                            print(f"     ✅ Fit Avaliado: {avaliacao.get('fit_percentual')}%")

                    except Exception as e:
                        print(f"  ⚠️ Erro ao processar vaga: {e}")
                        continue

                # ── Salvar checkpoint após cada busca concluída ──
                buscas_concluidas.add(chave_busca)
                with open(checkpoint_file, "w", encoding="utf-8") as f:
                    json.dump({
                        "vagas": vagas_processadas,
                        "buscas_concluidas": list(buscas_concluidas)
                    }, f, ensure_ascii=False, indent=2)
                print(f"  💾 Checkpoint salvo ({len(buscas_concluidas)}/{len(TERMOS_BUSCA)*len(LOCAIS_BUSCA)} buscas)")

        print("\nFinalizando e fechando navegador...")
        browser.close()

    if vagas_processadas:
        df = pd.DataFrame(vagas_processadas)
        df = df.sort_values(by="Fit (%)", ascending=False)
        df.to_excel(output_file, index=False)
        # Apagar checkpoint ao terminar com sucesso
        if os.path.exists(checkpoint_file):
            os.remove(checkpoint_file)
        print(f"\n✅ Busca finalizada! {len(vagas_processadas)} vagas salvas em: {output_file}")
    else:
        print("\nNenhuma vaga atendeu aos critérios ou houve erro na extração.")


if __name__ == "__main__":
    main()
