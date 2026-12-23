# V2 Phase 5.1: TechQA & watsonx Structural Audit

- Generated: `2026-12-13T20:33:54Z`
- **watsonxDocsQA (`1144` docs / `4910` section units):** doc BGE tokens p50=`441`, p90=`1512`, p99=`4850`; section unit p50=`79`, p90=`394`; tables=`495`, code_blocks=`737`
- **TechQA (`28481` docs / `80858` section units):** doc chars p50=`3166`, p90=`6682`, p99=`9623`; sample(n=2000) BGE tokens p50=`892`, p90=`1997`, p99=`3024`; error-code doc rate=`0.6775`
- Top TechQA Technote sections: `{'problem': 2789, 'error': 1232, 'resolving the problem': 394, 'cause': 179, 'abstract': 124, 'environment': 112, 'symptom': 75, 'solution': 25, 'diagnosis': 2}`
- Emitted policies: `configs/experiments/techqa_watsonx_chunking_policies.v2.yaml` (`watsonx: 240-320 tok`, `TechQA: 260-340 tok`, hard ceiling `<= 448`).
