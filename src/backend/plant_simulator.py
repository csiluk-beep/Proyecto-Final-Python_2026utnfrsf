import numpy as np
import pandas as pd


class PlantSimulator:
    def __init__(self, temp_coeff: float = -0.004, t_ref: float = 25.0):
        """
        temp_coeff: Coeficiente de pérdida por temperatura (ej. -0.4% / °C = -0.004)
        t_ref: Temperatura estándar de prueba STC (25 °C)
        """
        self.temp_coeff = temp_coeff
        self.t_ref = t_ref

    def apply_stochastic_noise(
        self,
        df: pd.DataFrame,
        irradiance_std: float = 15.0,
        temp_std: float = 0.5,
        wind_std: float = 0.4,
        seed: int | None = None,
    ) -> pd.DataFrame:
        """Inyecta ruido gaussiano sobre las lecturas meteorológicas."""
        rng = np.random.default_rng(seed)
        sim_df = df.copy()

        if "irradiancia" in sim_df.columns:
            noise_irr = rng.normal(0, irradiance_std, size=len(sim_df))
            sim_df["irradiancia_sim"] = np.clip(sim_df["irradiancia"] + noise_irr, 0, None)

        if "temperatura" in sim_df.columns:
            noise_temp = rng.normal(0, temp_std, size=len(sim_df))
            sim_df["temperatura_sim"] = sim_df["temperatura"] + noise_temp

        if "viento" in sim_df.columns:
            noise_wind = rng.normal(0, wind_std, size=len(sim_df))
            sim_df["viento_sim"] = np.clip(sim_df["viento"] + noise_wind, 0, None)

        return sim_df

    def simulate_telemetry(
        self,
        df_base: pd.DataFrame,
        power_col: str = "potencia_teorica_mw",
        soiling_loss: float = 0.05,
        inverter_eff: float = 0.96,
        event_type: str = "Ninguno",
        event_start_idx: int = 0,
        event_end_idx: int = 0,
        add_noise: bool = True,
        seed: int | None = None,
    ) -> pd.DataFrame:
        """
        Calcula la potencia real simulada aplicando física, ruido y eventos.
        - soiling_loss: 0.0 a 1.0 (ej. 0.05 = 5% de pérdida por suciedad)
        - inverter_eff: 0.0 a 1.0 (ej. 0.96 = 96% de eficiencia)
        - event_type: 'Ninguno', 'Mantenimiento', 'Sombreado Parcial'
        """
        df = self.apply_stochastic_noise(df_base, seed=seed) if add_noise else df_base.copy()
        temp_col = "temperatura_sim" if "temperatura_sim" in df.columns else "temperatura"

        # 1. Factor de degradación térmica (solo penaliza si T > 25 °C)
        delta_t = np.maximum(0.0, df[temp_col] - self.t_ref)
        thermal_factor = np.clip(1.0 + (self.temp_coeff * delta_t), 0.0, 1.0)

        # 2. Factor de suciedad e inversor
        soiling_factor = 1.0 - np.clip(soiling_loss, 0.0, 1.0)
        inv_factor = np.clip(inverter_eff, 0.0, 1.0)

        # Potencia con pérdidas físicas continuas
        df["potencia_simulada_mw"] = (
            df[power_col] * thermal_factor * soiling_factor * inv_factor
        )

        # 3. Aplicación de eventos discretos / fallas
        df["estado_planta"] = "Operación Normal"
        if event_type != "Ninguno" and event_end_idx > event_start_idx:
            mask = (df.index >= event_start_idx) & (df.index < event_end_idx)
            if event_type == "Mantenimiento":
                df.loc[mask, "potencia_simulada_mw"] = 0.0
                df.loc[mask, "estado_planta"] = "Mantenimiento (Fuera de Servicio)"
            elif event_type == "Sombreado Parcial":
                df.loc[mask, "potencia_simulada_mw"] *= 0.45  # Caída por defecto del 55%
                df.loc[mask, "estado_planta"] = "Falla: Sombreado Parcial"

        # 4. Diferencia / pérdida neta en MW
        df["perdida_mw"] = df[power_col] - df["potencia_simulada_mw"]
        return df


def simular_telemetria(df: pd.DataFrame, params: dict) -> pd.DataFrame:
    """Interfaz acoplada a src/frontend/tab_simulation.py."""
    sim = PlantSimulator()
    out = df.copy()

    temp_df = pd.DataFrame({
        "irradiancia": out["Irradiancia_Solar"],
        "temperatura": out["Temperatura"],
        "viento": out["Velocidad_Viento"],
        "potencia_teorica_mw": out["Potencia_MW"],
    })

    evento_ui = params.get("evento", "Ninguno")
    if evento_ui == "Mantenimiento (planta detenida)":
        evento_interno = "Mantenimiento"
    elif evento_ui == "Sombreado parcial":
        evento_interno = "Sombreado Parcial"
    else:
        evento_interno = "Ninguno"

    ini, fin = params.get("ventana_horas", (0, 0))
    ruido_pct = params.get("ruido_pct", 0)

    res = sim.simulate_telemetry(
        df_base=temp_df,
        power_col="potencia_teorica_mw",
        soiling_loss=params.get("soiling_pct", 0) / 100.0,
        inverter_eff=params.get("eficiencia_inversor_pct", 97) / 100.0,
        event_type=evento_interno,
        event_start_idx=ini,
        event_end_idx=fin + 1,
        add_noise=(ruido_pct > 0),
        seed=42,
    )

    potencia = res["potencia_simulada_mw"].to_numpy(dtype=float)

    # Modular amplitud del ruido según el slider de intensidad (%) de la UI
    if ruido_pct > 0:
        rng = np.random.default_rng(42)
        potencia = potencia * (1.0 + rng.normal(0.0, (ruido_pct / 100.0) * 0.5, size=len(potencia)))

    # Ajustar severidad exacta del sombreado parcial según el slider de la UI
    if evento_interno == "Sombreado Parcial" and "severidad_pct" in params:
        horas = np.arange(len(out))
        en_ventana = (horas >= ini) & (horas <= fin)
        # Revertimos el factor fijo 0.45 de la clase base y aplicamos la severidad elegida
        factor_sombra = 1.0 - (params["severidad_pct"] / 100.0)
        potencia = np.where(en_ventana, (potencia / 0.45) * factor_sombra, potencia)

    out["Potencia_Simulada_MW"] = np.clip(potencia, 0.0, None)
    out["Estado_Planta"] = res["estado_planta"].to_numpy()
    return out


def evaluar_rendimiento(
    df: pd.DataFrame, umbral: float = 0.80, irradiancia_min: float = 400.0
) -> list[tuple[str, str]]:
    """Evaluador de rendimiento y alertas automáticas (Semana 4)."""
    favorables = df[(df["Irradiancia_Solar"] >= irradiancia_min) & (df["Potencia_MW"] > 0)].copy()
    if favorables.empty:
        return []

    favorables["Rendimiento"] = favorables["Potencia_Simulada_MW"] / favorables["Potencia_MW"]
    bajas = favorables[favorables["Rendimiento"] < umbral]
    if bajas.empty:
        return []

    peor = bajas["Rendimiento"].min()
    primera = bajas["Tiempo"].iloc[0].strftime("%d/%m %H:%M")
    nivel = "crítica" if peor < 0.5 else "advertencia"
    mensaje = (
        f"Anomalía detectada: {len(bajas)} h con rendimiento inferior al {umbral:.0%} "
        f"bajo irradiancia favorable (>= {irradiancia_min:.0f} W/m²). "
        f"Peor rendimiento: {peor:.0%} (inicio: {primera})."
    )
    return [(nivel, mensaje)]


if __name__ == "__main__":
    df_test = pd.DataFrame({
        "irradiancia": [0.0, 250.0, 600.0, 950.0, 800.0, 100.0],
        "temperatura": [18.0, 22.0, 28.0, 35.0, 33.0, 24.0],
        "viento": [2.0, 3.5, 4.0, 5.0, 3.0, 1.5],
        "potencia_teorica_mw": [0.0, 12.5, 30.0, 47.5, 40.0, 5.0],
    })

    sim = PlantSimulator()
    df_falla = sim.simulate_telemetry(
        df_test,
        soiling_loss=0.10,
        inverter_eff=0.95,
        event_type="Mantenimiento",
        event_start_idx=3,
        event_end_idx=5,
        add_noise=True,
        seed=42,
    )
    assert (df_falla["potencia_simulada_mw"] >= 0).all()
    assert (df_falla.loc[3:4, "potencia_simulada_mw"] == 0.0).all()
    print("Validaciones internas OK.")