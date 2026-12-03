# Celda 20 · API REST de la rama temporal (archivo api_centinela.py, listo para desplegar)
# Cómo se despliega fuera de Colab: pip install fastapi uvicorn torch pandas, y luego
#   uvicorn api_centinela:app --host 0.0.0.0 --port 8000
# Necesita dos archivos junto a él: serie_semanal.csv (agregados municipio-semana) y el .pth de la RNN.
# Qué responde GET /pronostico/{divipola}?anio=AAAA&semana=SS (la semana t que ya se cerró):
#   la incidencia y los casos esperados en t + 1, la persistencia (los de la semana t), el umbral de brote
#   de t + 1 (cuartil 3 del canal endémico), si el pronóstico supera ese umbral con al menos 5 casos, y
#   una advertencia con el error conocido del modelo. GET /salud informa el modelo y su huella.
import hashlib, os
import numpy as np
import pandas as pd
import torch
from torch import nn
from fastapi import FastAPI, HTTPException

CARPETA_API = os.path.dirname(os.path.abspath(__file__))
RUTA_PESOS = os.path.join(CARPETA_API, "rama_b_rnn_w12_cambio.pth")
RUTA_SERIE = os.path.join(CARPETA_API, "serie_semanal.csv")
CELDAS = {"RNN": nn.RNN, "LSTM": nn.LSTM, "GRU": nn.GRU}


class Recurrente(nn.Module):
    """La misma arquitectura de la celda 19 de la Fase 2."""
    def __init__(self, tipo, n_paso, n_estaticas, oculta=64):
        super().__init__()
        self.celda = CELDAS[tipo](n_paso, oculta, batch_first=True)
        self.cabeza = nn.Sequential(nn.Linear(oculta + n_estaticas, 32), nn.ReLU(), nn.Linear(32, 1))

    def forward(self, x, s):
        salida, _ = self.celda(x)
        return self.cabeza(torch.cat([salida[:, -1], s], dim=1))


_ck = torch.load(RUTA_PESOS, map_location="cpu", weights_only=False)
CONFIG, NORM = _ck["config"], _ck["normalizacion"]
MODELO = Recurrente(CONFIG["tipo"], len(CONFIG["paso"]), len(CONFIG["estaticas"]), CONFIG["oculta"])
MODELO.load_state_dict(_ck["estado"]); MODELO.eval()
with open(RUTA_PESOS, "rb") as _fh:
    HUELLA = hashlib.sha256(_fh.read()).hexdigest()
W = CONFIG["ventana"]

# Variables por semana, igual que en la Fase 2 (celdas 13 y 18)
SERIE = pd.read_csv(RUTA_SERIE, dtype={"divipola": str}).sort_values(["divipola", "anio", "semana"]).reset_index(drop=True)
SERIE["log_inc"] = np.log1p(SERIE["incidencia"])
SERIE["log_lluvia"] = np.log1p(SERIE["lluvia"])
SERIE["sem_sin"] = np.sin(2 * np.pi * SERIE["semana"] / 52)
SERIE["sem_cos"] = np.cos(2 * np.pi * SERIE["semana"] / 52)
for col in ("log_inc", "t2m", "rh2m", "log_lluvia"):
    SERIE[col + "_z"] = (SERIE[col] - NORM["media_pasos"][col]) / NORM["desv_pasos"][col]
SERIE["log_q3_t1_z"] = (np.log1p(SERIE["q3_t1"]) - NORM["media_q3"]) / NORM["desv_q3"]
COLS_PASO = [c + "_z" if c in ("log_inc", "t2m", "rh2m", "log_lluvia") else c for c in CONFIG["paso"]]
MUNICIPIOS = SERIE.drop_duplicates("divipola").set_index("divipola")["municipio"].to_dict()
ERROR_CONOCIDO = ("Pronóstico de apoyo. En la prueba 2023–2025 este modelo tuvo un error cuadrático medio de 3,0 casos "
                  "por 100.000 habitantes, parecido al de la persistencia: compárelo siempre con ella y con el canal "
                  "endémico, y confirme con la vigilancia de campo antes de actuar.")


def entradas(filas):
    """Tensores (ventana de W semanas, variables estáticas) para las filas t indicadas."""
    X = np.stack([SERIE.loc[f - W + 1:f, COLS_PASO].to_numpy(np.float32) for f in filas])
    estaticas = []
    for f in filas:
        mun = "mun_" + SERIE.at[f, "municipio"]
        estaticas.append([SERIE.at[f, "log_q3_t1_z"]] + [1.0 if c == mun else 0.0 for c in CONFIG["estaticas"][1:]])
    return torch.from_numpy(X), torch.tensor(estaticas, dtype=torch.float32)


def pronosticar(filas):
    """Incidencia esperada en t + 1: la de t corregida por el cambio que predice la red."""
    X, S = entradas(filas)
    with torch.no_grad():
        z = MODELO(X, S).numpy().ravel()
    delta = z * NORM["desv_d"] + NORM["media_d"]
    return np.clip(np.expm1(SERIE.loc[filas, "log_inc"].to_numpy() + delta), 0, None)


app = FastAPI(title="Centinela del Dengue · pronóstico de casos (rama temporal)", version="fase3")


@app.get("/salud")
def salud():
    return {"estado": "ok", "modelo": f"{CONFIG['tipo']} · objetivo {CONFIG['objetivo']}", "ventana_semanas": W,
            "sha256_pesos": HUELLA, "semanas_en_la_serie": int(len(SERIE)), "municipios": MUNICIPIOS}


@app.get("/pronostico/{divipola}")
def pronostico(divipola: str, anio: int, semana: int):
    if divipola not in MUNICIPIOS:
        raise HTTPException(404, f"Municipio {divipola} no está en el sistema")
    fila = SERIE.index[(SERIE["divipola"] == divipola) & (SERIE["anio"] == anio) & (SERIE["semana"] == semana)]
    if len(fila) == 0:
        raise HTTPException(404, f"No hay datos de {anio}-SE{semana:02d} para {MUNICIPIOS[divipola]}")
    f = int(fila[0])
    if f - W + 1 < 0 or SERIE.at[f - W + 1, "divipola"] != divipola or pd.isna(SERIE.at[f, "q3_t1"]):
        raise HTTPException(422, "No hay 12 semanas previas o canal endémico para esa semana")
    inc = float(pronosticar([f])[0])
    pob = float(SERIE.at[f, "poblacion_t1"]) if pd.notna(SERIE.at[f, "poblacion_t1"]) else float(SERIE.at[f, "poblacion"])
    casos = inc * pob / 100_000
    umbral = float(SERIE.at[f, "q3_t1"])
    return {"municipio": MUNICIPIOS[divipola], "semana_cerrada": f"{anio}-SE{semana:02d}",
            "pronostico_semana_siguiente": {"incidencia_por_100mil": round(inc, 2), "casos_esperados": round(casos, 1)},
            "persistencia_semana_actual": {"incidencia_por_100mil": round(float(SERIE.at[f, "incidencia"]), 2),
                                           "casos": int(SERIE.at[f, "casos"])},
            "umbral_brote_semana_siguiente": round(umbral, 2),
            "supera_umbral": bool(inc > umbral and casos >= 5),
            "advertencia": ERROR_CONOCIDO, "modelo_sha256": HUELLA[:16]}
