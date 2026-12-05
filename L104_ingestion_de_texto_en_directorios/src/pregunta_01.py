from pathlib import Path
import pandas as pd


def pregunta_01():
    directorio = Path(__file__).resolve().parents[1]
    directorio_salida = directorio / "submission"
    directorio_salida.mkdir(exist_ok=True)

    for division in ["train", "test"]:
        directorio_datos = directorio / "data" / division
        filas = []

        for carpeta in sorted(directorio_datos.iterdir()):
            if carpeta.is_dir():
                sentimiento = carpeta.name

                for archivo in sorted(carpeta.glob("*.txt")):
                    frase = archivo.read_text(encoding="utf-8").strip()

                    filas.append({
                        "phrase": frase,
                        "target": sentimiento
                    })

        df = pd.DataFrame(filas, columns=["phrase", "target"])
        df.to_csv(
            directorio_salida / f"{division}_dataset.csv",
            index=False
        )