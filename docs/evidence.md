# Project 4 brief and source record

The group confirmed its assigned topic on 16 November 2026. Read [Project 4.pdf, page 1](https://blackboard.cuhk.edu.hk/ultra/courses/_267455_1/document/_7223237_1?view=content&state=view) in the live Blackboard PDF preview.

| Requirement | Assignment |
|---|---|
| Instrument | SPX European up-and-out call |
| Expiry and strike | 6 months; 105% of current spot |
| Case 1 | 115% barrier during only the last 3 months; daily monitoring |
| Case 2 | 115% barrier for the first 3 months; 125% for the last 3 months; daily monitoring |
| Case 3 | Barrier rises linearly from 115% to 125% over the full 6 months; weekly monitoring |
| Rebate | Zero in all three cases |
| Required methods | Plain Monte Carlo, antithetic variates and a freely chosen control variate |
| Required model comparison | Constant volatility versus local volatility |
| Presentation | Professional presentation, discussion, code and result tables |

The trade-date field in the PDF is blank. V1 uses a model year, normalized S0=100 and illustrative flat r=4%, q=1%, σ=20%. The local-volatility surface is an explicit synthetic function. Actual SPX prices, dividends, rates, trade date and an implied volatility surface will require a separately dated data set. See [the presentation submission](https://blackboard.cuhk.edu.hk/ultra/courses/_267455_1/assessment/_7513252_1/overview?courseId=_267455_1) for the 11 December 2026 cutoff at 23:59 UTC+8 and the three items one representative uploads.

existing: checked Blackboard, the FINA4150 lecture vault (especially L4, L5 and L7), published methods, the QuantLib barrier engine and the repository's existing offline preview and presentation builders. Reused the presentation and preview approach; rebuilt the pricing study for this assignment.

| ID | Reference | Use |
|---|---|---|
| P4 | [FINA4150 Project 4 PDF](https://blackboard.cuhk.edu.hk/ultra/courses/_267455_1/document/_7223237_1?view=content&state=view) | Required contract and methods |
| L5 | [FINA4150 lecture 5](https://blackboard.cuhk.edu.hk/ultra/courses/_267455_1/document/_7223221_1?view=content&state=view) | Exact GBM transitions, simulation, antithetics and control variates |
| L7 | [FINA4150 lecture 7](https://blackboard.cuhk.edu.hk/ultra/courses/_267455_1/document/_7223226_1?view=content&state=view) | Volatility surface connection |
| BS | [Black and Scholes, JPE, 1973](https://www.journals.uchicago.edu/doi/abs/10.1086/260062) | Replication and risk-neutral benchmark |
| BGK | [Broadie, Glasserman and Kou, Mathematical Finance, 1997](https://www.columbia.edu/~mnb2/broadie/Assets/bgk_mf.pdf) | Discrete/continuous distinction and asymptotic barrier shift |
| GS | [Glasserman and Staum, Operations Research, 2001](https://pubsonline.informs.org/doi/10.1287/opre.49.6.923.10018) | Conditional Monte Carlo for barrier payoffs and variance reduction |
| BBG | [Boyle, Broadie and Glasserman, JEDC, 1997](https://business.columbia.edu/sites/default/files-efs/pubfiles/4336/monte_carlo_methods_security_pricing.pdf) | Independent pilot and Monte Carlo error |
| LV | [Derman, Local Volatility lecture](https://emanuelderman.com/wp-content/uploads/2013/09/smile-lecture7.pdf) | Dupire inversion, forward equation and smile calibration concepts |
| QL | [QuantLib analytic barrier engine and tests](https://github.com/lballabio/QuantLib/blob/master/test-suite/barrieroption.cpp) | Public independent fixed-barrier benchmark fixtures |
| HOW | [Howison and Steinberg, Applied Mathematical Finance, 2007](https://people.maths.ox.ac.uk/howison/discbarrier.pdf) | Applicability and limitations of continuous corrections |

The primary Broadie–Glasserman–Kou paper uses β≈0.5826; the course's shortcut in L5 is a rounded teaching approximation. V1 uses exact-date monitoring for the targets, so it applies no continuity shift to their prices. The constant-barrier continuous control has its own matched expectation.
