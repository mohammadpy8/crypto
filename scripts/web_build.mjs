import {cpSync, mkdirSync} from "node:fs";
mkdirSync("public",{recursive:true});
cpSync("web","public",{recursive:true});
for(const path of ["assets/fonts","presentation/presentation.pdf","docs/report.fa.pdf","data/processed/daily.csv","results/charts"]) {
  cpSync(path,"public/"+path,{recursive:true});
}
