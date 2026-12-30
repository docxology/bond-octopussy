# Abstract

**Octopussy: FABERGÉ — Special-Agent Mission Software** (**Paired Detection: Spectral/UV Forgery Screening and Varnish Dating, Rail Min-Cost Flow and Trainset Circulation, Concealed-Device Sweep and Source Localization**), package
Octopussy v2026.12.29, implements three investigative
disciplines under the mission codename **FABERGÉ**, carried by
6 deterministic pipelines: each discipline pairs a
headline detector with a depth module that reads a different observable of the
same synthetic scenario. The pairing buys independence of *observable*, not of
sample — and, as the varnish result below shows, a second observable is not
automatically a second confirmation.

First, artifact forgery detection fingerprints painted objects by their
combined spectral reflectance and UV fluorescence. A ridge-regularized
non-negative least-squares fit identifies each object's pigment composition;
whether any pigment post-dates the object's claimed era, how strongly the
unexplained spectral residue resembles an anachronistic pigment (matched
filter), and the UV fluorescence reading jointly yield a forgery disposition.
Against a deterministic exhibit of 4 artifacts drawn
from a library of 14 pigments,
4 objects are screened and
2 flagged as forged or likely-forged, with the
all-modern composition *forged_dupe* carrying the highest score.
**Varnish-ageing kinetics** date two of those same artifacts from film
chemistry instead of composition, and the result is deliberately asymmetric.
The forger's fresh coat on *forged_dupe* is dated at
~2.8 years against a true
3 and rejected as
too_young in
32 of 32 noise
realizations. The century-old shellac on
*tsar_egg*, claimed
1910, is dated at ~155.5 years
against a true 116 and returns a verdict of
too_old — but the same ensemble scatters by
54.4 years and yields
3 distinct verdicts
(consistent×12, too_young×4, too_old×16) from that one genuine object,
because the kinetics saturate. The channel rejects a fresh coat; it decides
nothing about an old one.

Second, circus-cover smuggling logistics route 3
payload units over a 9-segment rail corridor as
minimum-cost flow via successive shortest paths; the resolved plan costs
780 unit-minutes and moves the payload with a makespan
of 260 minutes using 2
circus trains, inside the stated capacity and the
400-minute deadline. **Rolling-stock circulation**
then bounds the cover itself: 7 circus trips are
covered by a minimum of 2 trainsets (a matching of
5 successor links, 100
deadhead minutes), with a depot allocation costing
38.0 minutes. Two computed checks tie that schedule
to the routed plan: whether every routed leg is a scheduled trip
(True) and whether the fleet covers the trains
the flow needs (True).

Third, a concealed-device sweep over 100 detectors fuses
a radiation anomaly map with shape/mass anomaly screening of
4 cargo containers, flagging
hotspot@6,8, royal_egg and ranking hotspot@6,8 first.
**Radiation source localization** converts that alarm into a fix: weighted
Gauss–Newton estimation recovers the concealed source to within
0.046 metres of its true position, against a fitted
positional standard deviation of 0.061 metres (residual
10.781, converged: True).

Every pipeline is fully deterministic under a fixed seed (7),
producing reproducible, audit-ready provenance.
