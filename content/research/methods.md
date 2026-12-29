---
title: "AI, statistics, quantum & instrumentation"
weight: 5
blurb: "Open-source simulation and fitting tools, statistical methods, quantum algorithms, and in-ice instrumentation."
tag: methods
image: img/topics/methods.jpg
figure: img/figures/muon-tagging-assembly.jpg
draft_review: true
selected:
  - "2612.17778"
  - "2610.30894"
  - "2609.04695"
  - "2506.16530"
  - "2304.14526"
  - "2112.13804"
---

The shift from exploration to precision in neutrino telescopes needs new tools, and most of what our group builds is released to the community. We maintain a family of open-source packages. [nuSQuIDS](https://arxiv.org/abs/2112.13804) simulates neutrino oscillations and the propagation of high-energy neutrinos, which are relevant for neutrino telescopes; this package is now used by theorists and by IceCube, KM3NeT, Hyper-K, and DUNE. [LeptonInjector](https://arxiv.org/abs/2012.10449) generates neutrino interactions efficiently, and its extension [SIREN](https://arxiv.org/abs/2406.01745) includes the treatment of D-meson physics needed for tau-neutrino searches. SIREN also enables detailed phenomenological studies of current and next-generation neutrino detectors, e.g., MINERvA, DUNE, and even an eventual muon collider. [Prometheus](https://arxiv.org/abs/2304.14526) is the first open-source neutrino simulation that models the detailed response of any neutrino telescope geometry. It is currently used by the GraphNeT collaboration to assess machine-learning algorithms across all major neutrino observatories. [GollumFit](https://arxiv.org/abs/2506.04491), a high-energy neutrino analysis toolkit, performs binned-likelihood fits over tens of nuisance parameters, with the flux and detector systematics particular to neutrino telescopes built in; it grew out of the fitter behind IceCube's sterile-neutrino searches and is now the backbone of our new-physics analyses.

The second thread is machine learning and statistical methods for telescopes: low-power algorithms for in-situ reconstruction, trigger-level neural networks, waveform compression without information loss, the first super-resolution reconstruction of sparse telescope data, foundation models pre-trained on telescope pulses, and likelihoods that account for the finite size of Monte Carlo samples. We also explore quantum computers for data analysis, from event classification on IBM hardware to quantum-encoded reconstruction. In our work, we collaborate closely with groups and researchers through the [NSF Institute for Artificial Intelligence and Fundamental Interactions](https://iaifi.org), of which we are a member group.

The third is instrumentation. Our group developed the Muon Tagging Assembly (MTA), compact scintillator tiles read out by silicon photomultipliers inside IceCube Upgrade modules. The design builds on Prof. Reina Maruyama's (Yale) work on DM-Ice and on Prof. Spencer Axani's (Delaware) CosmicWatch project. Twenty assemblies were installed in the IceCube Upgrade; they tag about 15,000 muons a year to validate IceCube's angular reconstruction with in-situ measurements. We also operate a water tank in our lab to calibrate optical sensors for IceCube-Gen2.
