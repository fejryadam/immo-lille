from pathlib import Path
import requests
import time 


URLS = {
    2022 : "https://static.data.gouv.fr/resources/demandes-de-valeurs-foncieres-geolocalisees/20261020-114218/full-2022.csv.gz",
    2023 : "https://static.data.gouv.fr/resources/demandes-de-valeurs-foncieres-geolocalisees/20261020-114336/full-2023.csv.gz",
    2024 : "https://static.data.gouv.fr/resources/demandes-de-valeurs-foncieres-geolocalisees/20261020-114532/full-2024.csv.gz",
    2025 : "https://static.data.gouv.fr/resources/demandes-de-valeurs-foncieres-geolocalisees/20261020-114721/full-2025.csv.gz",
}

DOSSIER_RAW = Path("data/raw") 
def telecharger(url, destination):
    with requests.get(url, stream=True, timeout=60) as reponse :
        reponse.raise_for_status()
        with open(destination, "wb") as f :
            for morceau in reponse.iter_content(chunk_size=1024 * 1024):
                f.write(morceau)




def main():
    DOSSIER_RAW.mkdir(parents = True, exist_ok = True) #cree vraiment le dossier data/raw s'il n'existe pas
    for annee, url in URLS.items():
        destination = DOSSIER_RAW / f"dvf_{annee}.csv.gz"
        print(f"{annee} --> {destination}")

        if destination.exists():
            print (f"le fichier {destination} existe, on passe")
        else :
            print (f"le fichier {destination} n'existe pas, on le télécharge")
            telecharger(url, destination)
            print (f"le fichier {annee} a été téléchargé")


if __name__ == "__main__":
    main()


