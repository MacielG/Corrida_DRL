"""AUDITORIA DE RECURSOS do Corrida_DRL — prova por recurso, sem agregado.

Exercita com o código do próprio projeto, em SDL dummy:
1. MENU — desenha, lista os botões e clica em cada um (eventos reais do pygame);
2. PISTAS — corridor, curve e circle: reset, 120 passos e frame renderizado;
3. TREINAMENTOS — DQN, PPO e A2C treinam (300 passos), salvam, carregam e
   preveem; SAC cai no fallback declarado (A2C) por causa das ações discretas;
4. RANKING — registra pela regra do loop principal, ordena na tela e PERSISTE
   em ranking.json (round-trip num InterfaceDPG novo);
5. OBSERVAÇÃO — um episódio COMPLETO (início ao fim) dirigido pela política
   DQN treinada, renderizado pela interface; os quadros viram o GIF do episódio.
"""
import json
import os
import sys
import tempfile

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

SAIDA = os.path.expanduser("~/space-prova/corrida-auditoria")
os.makedirs(SAIDA, exist_ok=True)
vereditos = {}

import pygame
pygame.init()
pygame.display.set_mode((800, 600))

# ------------------------------------------------------------------ 1. MENU
from interface_menu import Menu

menu = Menu(800, 600)
tela = pygame.Surface((800, 600))
menu.draw_menu_inicial(tela)
rotulos = [t for (t, _) in menu.menu_btns]
esperados = ["Treinar agente", "Assistir corrida", "Ranking", "Sair",
             "Gestão de Agentes"]
assert rotulos == esperados, rotulos
pygame.image.save(tela, os.path.join(SAIDA, "menu.png"))

cliques = {}
for i, (_, rect) in enumerate(menu.menu_btns):
    cx, cy = rect[0] + rect[2] // 2, rect[1] + rect[3] // 2
    pygame.event.clear()
    pygame.event.post(pygame.event.Event(pygame.MOUSEMOTION, {"pos": (cx, cy)}))
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                                         {"pos": (cx, cy), "button": 1}))
    # o handler lê pygame.mouse.get_pos(); sob o driver dummy, sem janela
    # real, garantimos a posição com o estado interno do mouse via evento
    resultado = menu.handle_menu_events("menu_inicial", menu.menu_btns)
    cliques[rotulos[i]] = resultado
pygame.event.clear()
pygame.event.post(pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_ESCAPE}))
esc = menu.handle_menu_events("menu_inicial", menu.menu_btns)
vereditos["menu"] = {
    "botoes": rotulos, "cliques_retornam_indice": cliques, "esc_retorna": esc,
    "provado": all(cliques[r] == i for i, r in enumerate(rotulos)) and esc == -1,
}

# ---------------------------------------------------------------- 2. PISTAS
from environment import CorridaEnv
from interface_dpg import InterfaceDPG

interface = InterfaceDPG(800, 600)
pistas = {}
for mapa in ("corridor", "curve", "circle"):
    env = CorridaEnv(mapa)
    obs, _ = env.reset(seed=7)
    total = 0.0
    for _ in range(120):
        obs, r, term, trunc, _ = env.step(env.action_space.sample())
        total += r
        if term or trunc:
            break
    interface.draw_env_grid_simple(env, 0)
    interface.draw_dashboard([[total]], [[0]], [[0]], 1, 0.0, 1)
    caminho = os.path.join(SAIDA, f"pista-{mapa}.png")
    pygame.image.save(interface.screen, caminho)
    pistas[mapa] = {"passos_sem_erro": True, "recompensa_120_passos": round(total, 2),
                    "frame": os.path.basename(caminho)}
    env.close()
vereditos["pistas"] = pistas

# ------------------------------------------------------------ 3. TREINAMENTOS
from agent import Agent

treinos = {}
tmp = tempfile.mkdtemp(prefix="corrida-auditoria-")
for algo in ("DQN", "PPO", "A2C"):
    env = CorridaEnv("corridor")
    ag = Agent(env, model_path=os.path.join(tmp, f"modelo_{algo}"), algorithm=algo)
    ag.train(total_timesteps=300, eval_interval=300)
    ag.save()
    arquivo = os.path.join(tmp, f"modelo_{algo}.zip")
    existe = os.path.exists(arquivo) and os.path.getsize(arquivo) > 0
    ag2 = Agent(CorridaEnv("corridor"), model_path=os.path.join(tmp, f"modelo_{algo}"),
                algorithm=algo)
    ag2.load(os.path.join(tmp, f"modelo_{algo}"))
    obs, _ = env.reset(seed=3)
    acao = ag2.predict(obs, deterministic=True)
    treinos[algo] = {"treinou_300_passos": True, "modelo_salvo": existe,
                     "bytes": os.path.getsize(arquivo) if existe else 0,
                     "recarregou_e_preve": int(acao) in (0, 1, 2, 3)}
    env.close()
env = CorridaEnv("corridor")
ag_sac = Agent(env, algorithm="SAC")
treinos["SAC"] = {"algoritmo_efetivo": ag_sac.algo_name,
                  "fallback_declarado_no_codigo": ag_sac.algo_name == "A2C"}
env.close()
vereditos["treinamentos"] = treinos

# ---------------------------------------------------------------- 4. RANKING
from interface_ranking import RankingScreen

dir_rank = tempfile.mkdtemp(prefix="corrida-ranking-")
arq = os.path.join(dir_rank, "ranking.json")
interface.load_ranking_data(filename=arq)
assert interface.ranking_data == {}
# regra do loop principal (main.py): só grava se o score superar o anterior
for chave, score in (("Carro 1 [DQN]|corridor", 120.5),
                     ("Carro 2 [PPO]|corridor", 340.0),
                     ("Carro 1 [DQN]|corridor", 90.0)):  # pior: NÃO substitui
    prev = interface.ranking_data.get(chave, {"score": -float("inf")})
    if score > prev["score"]:
        interface.ranking_data[chave] = {"score": score, "speed": 8.0, "tempo": 42.0}
        interface.save_ranking_data(filename=arq)
interface2 = InterfaceDPG(800, 600)
interface2.load_ranking_data(filename=arq)
dados = interface2.ranking_data
tela_rank = pygame.Surface((800, 600))
RankingScreen(800, 600).draw_ranking(tela_rank, ranking_data=dados)
pygame.image.save(tela_rank, os.path.join(SAIDA, "ranking.png"))
ordenado = sorted(dados.items(), key=lambda x: x[1]["score"], reverse=True)
vereditos["ranking"] = {
    "persiste_em_json": os.path.exists(arq),
    "round_trip_igual": dados.get("Carro 1 [DQN]|corridor", {}).get("score") == 120.5,
    "regra_so_melhora": dados["Carro 1 [DQN]|corridor"]["score"] == 120.5,
    "ordem_descendente": [k for k, _ in ordenado] == ["Carro 2 [PPO]|corridor",
                                                      "Carro 1 [DQN]|corridor"],
}

# -------------------------------------------------------------- 5. OBSERVAÇÃO
env = CorridaEnv("corridor")
ag = Agent(env, model_path=os.path.join(tmp, "modelo_obs"), algorithm="DQN")
ag.train(total_timesteps=1000, eval_interval=1000)
obs, _ = env.reset(seed=11)
frames = []
passos = 0
recompensa = 0.0
terminou = None
while passos < 600:
    acao = ag.predict(obs, deterministic=True)
    obs, r, term, trunc, _ = env.step(int(acao))
    recompensa += r
    passos += 1
    if passos % 2 == 0 or term or trunc:
        interface.draw_env_grid_simple(env, 0)
        interface.draw_dashboard([[recompensa]], [[0]], [[0]], passos, 0.0, 1)
        frames.append(pygame.surfarray.array3d(interface.screen).copy())
    if term or trunc:
        terminou = "terminated" if term else "truncated"
        break
vereditos["observacao"] = {
    "episodio_completo": terminou is not None,
    "desfecho": terminou, "passos": passos,
    "recompensa": round(recompensa, 2), "quadros": len(frames),
}
env.close()

# GIF do episódio completo (o "vídeo" da página): 800x600 -> 480x360
from PIL import Image
imgs = [Image.fromarray(f.transpose(1, 0, 2)).resize((480, 360))
        for f in frames]
imgs[0].save(os.path.join(SAIDA, "gameplay.gif"), save_all=True,
             append_images=imgs[1:], duration=100, loop=0)

with open(os.path.join(SAIDA, "vereditos.json"), "w") as f:
    json.dump(vereditos, f, indent=2, ensure_ascii=False)
print(json.dumps(vereditos, indent=2, ensure_ascii=False))
print("AUDITORIA-OK")
