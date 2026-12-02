import pandas as pd
from pathlib import Path
import duckdb 

annee = [2022, 2023, 2024, 2025]

dossier = Path("data/interim")
def main():
    dossier.mkdir(parents = True, exist_ok = True) 
    for i in annee :
            duckdb.sql(f"""
                       COPY( 
                   SELECT *
                   FROM read_csv('data/raw/dvf_{i}.csv.gz', delim=',',quote='"', header=True, all_varchar=true) 
                        WHERE code_commune IN ( SELECT code_commune FROM read_csv('data/reference/communes_mel.csv', types={{'code_commune':'VARCHAR'}}))
                     ) TO 'data/interim/dvf_{i}.parquet' (FORMAT parquet)
                     """) 
            
if __name__ == "__main__":
    main()
