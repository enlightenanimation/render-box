# Sources

Every sentence in this skill was written for it; nothing is copied from these sources. Licences are as each source
states them; "unstated" means only facts were taken and nothing may be re-hosted.

- **git mergetool and rerere**, https://git-scm.com/docs/git-mergetool and https://git-scm.com/book/en/v2/Git-Tools-Rerere, GPL-2.0 software, book CC BY-NC-SA 3.0 (facts only): three inputs (base, ours, theirs); a replayed resolution can return a wrong answer unseen, so every decision carries a reason.
- **Perforce p4 resolve**, https://www.perforce.com/manuals/cmdref/Content/CmdRef/p4_resolve.html, unstated (facts only): accept one-sided changes automatically, never auto-merge binaries, never take one side for every file.
- **Unity Smart Merge**, https://docs.unity3d.com/Manual/SmartMerge.html, unstated (facts only): merge what is understood, hand only the leftover conflicts on.
- **OpenUSD strength ordering**, https://docs.nvidia.com/learn-openusd/latest/creating-composition-arcs/strength-ordering/index.html, unstated (facts only): layer strength is not intent, so overrides are used only where the sides own separate objects.
- **MergeBERT**, https://arxiv.org/abs/2109.00084, unstated (facts only): resolving by a closed set of primitive choices, then checking, rather than generating a resolution.
- **git merge conflict style diff3**, https://git-scm.com/docs/git-merge, GPL-2.0 software (facts only): the marker layout with the base section, and adjacent changes counted as a conflict.
