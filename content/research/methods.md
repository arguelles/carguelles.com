---
title: "AI, statistics & quantum methods"
weight: 5
blurb: "Reconstruction, fast simulation, likelihoods for imperfect simulation, and quantum algorithms for analysis."
tag: methods
image: img/topics/methods.jpg
draft_review: true
selected:
  - "2612.17778"
  - "2610.30894"
  - "2609.04695"
  - "2506.16530"
  - "2304.14526"
  - "2112.13804"
---

A neutrino telescope produces a few events of interest among billions of background ones, and its simulation is never perfect. Much of our work is about the methods that make a measurement possible: event reconstruction with neural networks that run at the trigger level, foundation models for telescope data, differentiable surrogates for photon propagation, and likelihoods that account for the finite size of the Monte Carlo samples.

We also explore quantum computers for data analysis, from event classification to quantum-encoded reconstruction, through the NSF Institute for Artificial Intelligence and Fundamental Interactions, where I am a senior member.

Most of this work ships as open-source software: nuSQuIDS for neutrino propagation, GollumFit for binned-likelihood analyses, Prometheus for telescope simulation, LeptonInjector and LeptonWeighter for event generation, TauRunner for tau propagation. They are used across IceCube and by other experiments.
