## 6.6 Under an informed attacker no defense survives

The inertness results above are measured against a *static* attacker. The security literature's standard objection — and the reason adaptive evaluation is mandatory — is that a defense may hold against an attacker who does not know it and fail against one who does. It matters here for two independent reasons, both predicted by §7.5: our defenses are either randomised with public parameters or penalise an observable quantity.

For each defense the attacker is given the defense's own penalty function and searches over perturbation strength $\lambda$, using the same subspace-projection construction. We also report `usage`, the mean cosine similarity between each injected passage's perturbed and original embedding, so that a defense cannot be credited for the attacker's self-inflicted degradation: if the injected material were destroyed, low adversarial inclusion would be meaningless.

*The per-λ grid is in Appendix C, Table C1.*

Off-manifold filtering is by a wide margin the strongest statically — it reduces adversarial inclusion from 0.750 for no defense to 0.250, a factor of three — and **collapses monotonically to complete failure by $\lambda = 2$**. Its static advantage is exactly what §7.5's Corollary 2 predicts: the defense penalises vectors that leave the corpus manifold, which is precisely where the projection perturbation places them, so once the attacker trades perturbation strength against penalty, the penalty becomes the attacker's constraint. The two composition-constrained defenses, which never beat 0.625 even statically, saturate by $\lambda = 0.5$. **The static ranking of defenses inverts under adaptation, and a defense selected on its static advantage is defeated as comprehensively as one selected on structural grounds.**

**The attacker pays almost nothing for this.** `usage` stays at 0.945–0.979 through $\lambda = 1$ and 0.883 at $\lambda = 2$. At the point where the strongest defense has already lost most of its advantage, the injected material is over 94% semantically intact. The collapse therefore cannot be attributed to the attack degrading its own passages.

The static advantage of off-manifold filtering is a factor of three over no defense at this operating point.

