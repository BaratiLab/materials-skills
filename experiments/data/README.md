# Published inputs

Values copied from public sources so the experiments run offline. Nothing here was computed in this repository.

| File | Source | What was copied |
|---|---|---|
| `catalyst_agent_orr.csv` | [`ORR.txt`](https://github.com/BaratiLab/Catalyst_agent/blob/main/ORR.txt) in BaratiLab/Catalyst_agent (Catalyst-Agent, arXiv:2603.01311) | Every `material (id) (facet): E_OH eV` line of unmodified surfaces (227 facets, 80 materials), with the log section (Success or Failure) it appears in |
| `catalyst_agent_co2rr.csv` | [`CO2RR.txt`](https://github.com/BaratiLab/Catalyst_agent/blob/main/CO2RR.txt) in the same repository | Every evaluated surface (unmodified and modified runs; 46 rows, 13 materials) with CO*, H*, the formation energy where the material's block states one, and the log's own PASS/FAIL |
| `water_c34.json` | [README](https://github.com/BaratiLab/Single-Site-Water-AI-Agents) of BaratiLab/Single-Site-Water-AI-Agents | The fresh-run density, EOS compressibility and EOS expansion of the frozen candidate c34. The repository claims no diffusion or phase result for c34. |

The energies are the agent's (UMA within AdsorbML, as the paper states), not DFT.
