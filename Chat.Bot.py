import re
from datetime import datetime, time, timedelta

# ==============================
# CONFIGURAÇÕES DO SALÃO
# ==============================

horario_abertura = time(9, 30)
horario_fechamento = time(20, 0)

funcionarias = {
    "carla": {
        "nome": "Carla Oliveira",
        "funcao": "Cabelereira",
        "dias": ["terça", "quarta", "quinta", "sexta", "sábado"],
        "servicos": [
            "corte", "escova", "hidratação", "progressiva",
            "botox", "luzes", "pintura", "mechas", "chapinha"
        ],
        "agenda": {}   # ← memória dos agendamentos
    },
    "patricia": {
        "nome": "Patrícia",
        "funcao": "Manicure",
        "dias": ["terça", "quarta", "quinta", "sexta", "sábado"],
        "servicos": [
            "unha", "gel", "fibra", "spa", "pedicure", "manicure", "cutilagem"
        ],
        "agenda": {}   # ← memória dos agendamentos
    }
}

# ==============================
# FUNÇÕES DO CHAT
# ==============================

def pegar_saudacao():
    hora = datetime.now().hour
    if 5 <= hora < 12:
        return "Bom dia"
    elif 12 <= hora < 18:
        return "Boa tarde"
    else:
        return "Boa noite"


def reconhecer_horario(texto):
    # Casos 14h, 14:00, 14 horas
    match = re.search(r"(\d{1,2})[:h ]?(\d{0,2})", texto)
    if match:
        h = int(match.group(1))
        m = int(match.group(2)) if match.group(2) else 0
        try:
            return time(h, m)
        except:
            pass

    # "9 e meia"
    meia = re.search(r"(\d{1,2})\s*e meia", texto)
    if meia:
        return time(int(meia.group(1)), 30)

    return None


def dentro_do_horario(h):
    return horario_abertura <= h <= horario_fechamento


def descobrir_data(texto):
    texto = texto.lower()
    hoje = datetime.now()

    # HOJE
    if "hoje" in texto:
        return hoje

    # AMANHÃ
    if "amanhã" in texto:
        return hoje + timedelta(days=1)

    # DIAS DA SEMANA
    dias_semana = {
        "segunda": 0, "terça": 1, "terca": 1, "quarta": 2,
        "quinta": 3, "sexta": 4, "sábado": 5, "sabado": 5, "domingo": 6
    }

    for nome, idx in dias_semana.items():
        if nome in texto:
            dias_ate = (idx - hoje.weekday()) % 7
            return hoje + timedelta(days=dias_ate)

    # "dia 22"
    dia_num = re.search(r"dia\s*(\d{1,2})", texto)
    if dia_num:
        dia = int(dia_num.group(1))
        mes_atual = hoje.month
        ano = hoje.year
        try:
            return datetime(ano, mes_atual, dia)
        except:
            return None

    return None


def descobrir_funcionaria(texto):
    texto = texto.lower()
    for key, info in funcionarias.items():
        for s in info["servicos"]:
            if s in texto:
                return info
    return None


def listar_servicos():
    texto = "\n✨ *Serviços disponíveis*\n\n"
    texto += "💇 **Cabelo – Carla**\n"
    for s in funcionarias["carla"]["servicos"]:
        texto += f"- {s}\n"
    texto += "\n💅 **Unhas – Patrícia**\n"
    for s in funcionarias["patricia"]["servicos"]:
        texto += f"- {s}\n"
    return texto


def horario_disponivel(funcionaria, data, hora):
    data_str = data.strftime("%d/%m")
    if data_str not in funcionaria["agenda"]:
        return True
    return hora.strftime("%H:%M") not in funcionaria["agenda"][data_str]


def registrar_agendamento(funcionaria, data, hora, cliente):
    data_str = data.strftime("%d/%m")
    if data_str not in funcionaria["agenda"]:
        funcionaria["agenda"][data_str] = {}

    funcionaria["agenda"][data_str][hora.strftime("%H:%M")] = cliente


# ==============================
# CHAT PRINCIPAL
# ==============================

def chat_salao():

    print(f"{pegar_saudacao()}! Seja bem-vindo(a) ao *Studio KA* 💖")
    print("Sou o assistente virtual do salão. Como posso te ajudar hoje?\n")

    estado = {
        "servico": None,
        "funcionaria": None,
        "data": None,
        "hora": None
    }

    while True:

        mensagem = input("Cliente: ").lower().strip()

        if mensagem in ["sair", "tchau", "encerrar"]:
            print("Assistente: Foi um prazer atender você! Até mais! 💕")
            break

        # Perguntar hora atual
        if "que horas" in mensagem:
            print(f"Assistente: Agora são {datetime.now().strftime('%H:%M')}.")
            continue

        # Perguntar dia
        if "que dia" in mensagem:
            agora = datetime.now()
            dias = ["segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo"]
            print(f"Assistente: Hoje é {dias[agora.weekday()].title()}, dia {agora.day}.")
            continue

        # Listar serviços
        if "serviço" in mensagem or "serviços" in mensagem:
            print(listar_servicos())
            continue

        # Identificar serviço
        if not estado["servico"]:
            fun = descobrir_funcionaria(mensagem)
            if fun:
                estado["funcionaria"] = fun
                estado["servico"] = mensagem
                print(f"Assistente: Perfeito! O serviço será feito por {fun['nome']} ({fun['funcao']}).")
                print("Qual dia você deseja?")
                continue

        # Identificar data
        if estado["servico"] and not estado["data"]:
            data = descobrir_data(mensagem)
            if data:
                estado["data"] = data
                print(f"Assistente: Certo! Dia {data.strftime('%d/%m')} então.")
                print("Agora, qual horário deseja?")
                continue

        # Identificar horário
        if estado["data"] and not estado["hora"]:
            hora = reconhecer_horario(mensagem)
            if hora:
                if not dentro_do_horario(hora):
                    print("Assistente: ❌ O salão funciona apenas das 9:30 às 20:00.")
                    continue

                func = estado["funcionaria"]
                if not horario_disponivel(func, estado["data"], hora):
                    print("Assistente: ❌ Esse horário já está ocupado. Pode escolher outro?")
                    continue

                estado["hora"] = hora
                registrar_agendamento(func, estado["data"], hora, "Cliente")

                print(f"\n✨ *Agendamento confirmado!* ✨")
                print(f"📅 Data: {estado['data'].strftime('%d/%m')}")
                print(f"⏰ Horário: {estado['hora'].strftime('%H:%M')}")
                print(f"👩 Profissional: {func['nome']} ({func['funcao']})")
                print("Assistente: Precisa de algo mais? 😊\n")

                # Reset do fluxo
                estado = {"servico": None, "funcionaria": None, "data": None, "hora": None}
                continue

        print("Assistente: Não entendi. Pode explicar de outro jeito? 😊")


# ==============================
# INICIAR CHAT
# ==============================
chat_salao()
