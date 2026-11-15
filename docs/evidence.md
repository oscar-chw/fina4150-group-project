# Brief and research record

Verified 16 November 2026 in CUHK Blackboard:

- [2026–27 FINA4150A course outline](https://blackboard.cuhk.edu.hk/ultra/courses/_267455_1/document/_7223217_1?view=content&state=view), PDF p. 2: price a structured or exotic product; group project worth 30%.
- [Project presentation](https://blackboard.cuhk.edu.hk/ultra/courses/_267455_1/assessment/_7513252_1/overview?courseId=_267455_1): one representative submits PowerPoint, video and code, due 11 December 2026, 23:59 UTC+8. Group 6 workspace listed the assignment only. No video length or detailed marking rubric was visible in the course outline or assessment overview. No submission attempted.
- Course bridges: L2 Black–Scholes and replication; L3 Brownian covariance; L4 Itô, risk-neutral measure and GBM; L5 Monte Carlo; L7 volatility surfaces; L10 numerical PDE; L11 SV/SLV. L8's “Asian Dynamics” covers Asian markets, not Asian average options.

existing: checked the course vault, Blackboard, GitHub/CLI, presentation tools, and published methods below. The existing vault is course study material. A small standalone model and offline HTML preview meet the project need without redistributing it.

## Primary references

| ID | Reference | What we use |
|---|---|---|
| BS | [Black & Scholes (1973), JPE](https://www.journals.uchicago.edu/doi/abs/10.1086/260062) | Replication foundations and terminal European check |
| KV | [Kemna & Vorst (1990), JBF](https://www.sciencedirect.com/science/article/pii/0378426690900395) | Average-value option pricing with simulation and variance reduction |
| BBG | [Boyle, Broadie & Glasserman (1997), JEDC, §2.3](https://business.columbia.edu/sites/default/files-efs/pubfiles/4336/monte_carlo_methods_security_pricing.pdf) | Same-path geometric control and pilot/evaluation split |
| GL | [Glasserman (2003), Springer](https://doi.org/10.1007/978-0-387-21617-1) | Monte Carlo and sampling error reference |
| TW | [Turnbull & Wakeman (1991), JFQA](https://doi.org/10.2307/2331213) | Moment-based approximation family; implementation here derives exact discrete moments and matches two moments |
| VEC | [Večeř (2001), JCF](https://www.risk.net/journal-of-computational-finance/2160453/a-new-pde-approach-for-pricing-arithmetic-average-asian-options) | One-dimensional PDE candidate for a separate benchmark |
| CME | [NYMEX Chapter 341](https://www.cmegroup.com/content/dam/cmegroup/rulebook/NYMEX/3/341.pdf) | Actual monthly WTI average settlement payoff; motivating analogy only |

Source depth: Blackboard outline/assessment, BBG §2.3 and NYMEX payoff rule inspected; some journal entries verified through publisher metadata/abstracts. No private lecture text or group identities are redistributed. This preparation should be understood, independently rerun and checked against course AI/disclosure rules before submission.
