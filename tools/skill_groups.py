"""The six groups the README and the video tour use, in order. Each skill appears exactly once.
Discover groups follow the pipeline's flows; the Trust group holds the simulator checks.
tests/test_coherence.py checks that the README's tables follow this order."""
GROUPS = [
    ("Discover", "Run the project and the data", "Used by every flow: the project tracker, the literature, the data, the metrics and the choice of what to run next.",
     ["materials-pipeline", "materials-literature-rag", "materials-data", "materials-eval", "candidate-selection"]),
    ("Discover", "Crystals, alloys and processing", "The `crystal`, `alloy` and `process` flows: build and check structures, relax them, test their stability against competing phases, predict properties without leakage, and find a printing window.",
     ["crystal-structure-tools", "alloy-design", "mlip-relaxation", "crystal-property-ml", "crystal-augmentation", "crystal-text", "additive-manufacturing", "phase-stability"]),
    ("Discover", "Catalysts", "The `catalyst` flow: build the surface, compute or predict adsorption energies, then screen them against the reaction's windows.",
     ["catalyst-adsorption", "adsorption-energy-ml", "catalyst-screening"]),
    ("Discover", "Porous materials, membranes and ions", "The `framework` flow (pore geometry of MOFs) and the `membrane` flow (sieving by hydrated size, and ions in charged channels).",
     ["mof-design", "membrane-nanopore", "ion-nanoconfinement"]),
    ("Discover", "Polymers and CO2 solvents", "The `polymer` flow (repeat unit, prediction, then MD) and the `solvent` flow for ionic liquids.",
     ["polymer-design", "polymer-property-ml", "polymer-md", "ionic-liquid-co2"]),
    ("Trust", "Checking the simulator", "The `simulator` flow and the lower rungs of the trust ladder: inputs, functional, force field and simulated properties. The data and models rungs are covered by skills listed above.",
     ["simulation-input-lint", "xc-functional-check", "mlff-md-stability", "water-model-validation", "thermal-transport-md", "phase-field"]),
]


def heading(half, title):
    """The README heading for a group, e.g. 'Discover: catalysts' or 'Trust: checking the simulator'."""
    t = title if title.startswith("CO2") else title[0].lower() + title[1:]
    return f"{half}: {t}"
