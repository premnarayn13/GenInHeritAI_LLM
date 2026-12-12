"""Generate >= 200 varied labelled questions per intent (T01-T12 + OUT_OF_SCOPE) across 4 role styles."""

from __future__ import annotations

import json
import random
from pathlib import Path

INTENT_TEMPLATES: dict[str, list[str]] = {
    "T01": [
        "What is certified for {person}?",
        "Show verified facts in the record for {person}.",
        "Tell me everything confirmed about {person} in {gene}.",
        "What test results do we have on file for {person}?",
        "Read the documented provenance and lab details for {person}.",
        "What did the genetic report say for {person}?",
        "Recall the verified genotype and phenotypes for {person}.",
        "List the confirmed clinical records for {person}.",
        "Look up the epistemic status of {person} at {gene}.",
        "Summarize the certified ledger entries for {person}.",
        "Which lab signed the report for {person} regarding {gene}?",
        "What is the assay scope and CLIA evidence for {person}?",
    ],
    "T02": [
        "Who carries {variant} across generations?",
        "Map the {gene} variant across the pedigree.",
        "Show where {phenotype} appears in the family tree.",
        "Which family members carry the {gene} mutation across generations?",
        "Trace the distribution of {variant} across all relatives.",
        "Plot who is affected and who is untested in the family pedigree.",
        "Map every carrier of {gene} on the family tree.",
        "Highlight affected generations for {phenotype}.",
        "Which individuals across generations have {gene} testing recorded?",
        "Show pedigree carrier distribution for {variant}.",
        "Where does {phenotype} cluster in this family tree?",
        "Display across-generation segregation map of {gene}.",
    ],
    "T03": [
        "How was {variant} inherited by {person}?",
        "Deduce the mode of inheritance explaining {gene} in this family.",
        "Could this {gene} variant in {person} be de novo or inherited?",
        "What inheritance mechanism best explains the pedigree pattern for {gene}?",
        "Trace how {person} inherited {variant} from parents.",
        "Is autosomal dominant, recessive, or X-linked transmission most consistent for {gene}?",
        "Determine the most plausible genetic transmission model for {person}.",
        "Did {person} receive the {variant} allele maternally or paternally?",
        "Evaluate inheritance hypotheses for {gene} in this family.",
        "Infer whether {variant} is germline inherited or de novo in {person}.",
        "Rank the competing inheritance modes for {gene}.",
        "What mode of inheritance fits the affected relatives in {gene}?",
    ],
    "T04": [
        "Why is maternal inheritance ruled out for {gene}?",
        "Explain the evidence behind excluding X-linked inheritance.",
        "Why is the deduction marked UNRESOLVED for {person}?",
        "Give the evidence-linked rationale for ruling out autosomal recessive inheritance.",
        "Why did the lattice eliminate {moi} hypothesis?",
        "Explain why {person} is an obligate carrier based on proven evidence.",
        "Clarify why we cannot rule out a deletion from Sanger alone for {person}.",
        "Walk through the reasoning that supports dominant inheritance here.",
        "Why does {phenotype} fail to exclude reduced penetrance in {person}?",
        "Explain the justification for flagging homology risk on {gene}.",
        "How do the falsifiers lead to the conclusion on {gene}?",
        "Explain why {moi} cannot be excluded yet in this family.",
    ],
    "T05": [
        "What is the chance a future child of {person} is affected?",
        "Predict recurrence risk for the couple in the next pregnancy.",
        "Estimate carrier probability for untested sibling {person}.",
        "What is the age-dependent onset risk for {person} carrying {gene}?",
        "Calculate the future offspring risk of inheriting {variant}.",
        "What is the probability {person} develops {phenotype} by age {age}?",
        "Predict transmission likelihood of {gene} to the unborn child.",
        "Forecast recurrence risk given reduced penetrance in {gene}.",
        "What are the odds that {person} is a silent carrier?",
        "Estimate likelihood that an offspring inherits {variant}.",
        "Predict penetrance-adjusted carrier risk for {person}.",
        "What is the pregnancy recurrence chance for {gene}?",
    ],
    "T06": [
        "What is the inbreeding coefficient of {person}?",
        "Calculate the kinship coefficient between {person} and {person2}.",
        "Compute exact Mendelian outcome probability for an AR carrier cross.",
        "Calculate Wright relationship coefficient phi for {person} and {person2}.",
        "Compute the segregation LOD score for {variant}.",
        "What is the numerical Bayesian posterior probability for {person}?",
        "Compute exact inbreeding value F for child {person}.",
        "Calculate age-adjusted Bayesian carrier probability at age {age}.",
        "Give exact fraction kinship coefficient between parents of {person}.",
        "Calculate Mendelian probability that unaffected sibling {person} is a carrier.",
        "Compute exact penetrance probability using {gene} curve at age {age}.",
        "Calculate coefficient of relationship r between {person} and {person2}.",
    ],
    "T07": [
        "Show all variants classified likely pathogenic in this family.",
        "Search the ledger for all records in gene {gene}.",
        "Look up ClinVar assertions and gnomAD allele frequency for {variant}.",
        "Find all individuals with HPO term {phenotype}.",
        "Search literature references for {gene} and {phenotype}.",
        "Find variants with homozygosity or hemizygosity in this family.",
        "Query ClinVar and population frequency for {variant}.",
        "Search family records for tier T1 lab reports mentioning {gene}.",
        "Look up known inheritance mode validity for {gene}.",
        "Find matching HPO phenotype records across {gene}.",
        "Search for rare variants with allele frequency below 0.001.",
        "List all heterozygous variants stored for {person}.",
    ],
    "T08": [
        "How many carriers per generation are recorded?",
        "Aggregate variant counts by gene across the cohort.",
        "Count affected versus unaffected carriers per generation.",
        "Summarize cohort statistics for {gene} across consented families.",
        "Provide total counts by epistemic state across generations.",
        "Aggregate phenotype onset distributions across cohort groups.",
        "How many tested and untested individuals exist in each generation?",
        "Show pooled generation carrier counts with suppression.",
        "Compute cohort-wide summary metrics for {phenotype}.",
        "Tabulate counts of pathogenic variants aggregated by gene.",
        "How many families in the cohort carry {gene} variants?",
        "Aggregate carrier frequencies per generation bin.",
    ],
    "T09": [
        "Compare {person} and {person2} genotypes and phenotypes.",
        "Contrast the clinical features between {person} and {person2}.",
        "Compare ledger version 1 against version 2 changes.",
        "How do {person} and {person2} differ in HPO phenotype similarity?",
        "Compare de-identified family cohorts A and B for {gene}.",
        "Side by side comparison of variant zygosity in {person} vs {person2}.",
        "Compare onset ages and penetrance profiles between {person} and {person2}.",
        "Contrast segregation patterns of two variants in {gene}.",
        "How does {person} compare to {person2} in assay coverage?",
        "Compare phenotypic overlap score between {person} and {person2}.",
        "Compare hypotheses AD and XLR side by side.",
        "Contrast features of generation II versus generation III individuals.",
    ],
    "T10": [
        "Are there conflicting lab reports in this family?",
        "Verify pedigree integrity rules R1 to R9 for this family.",
        "Check whether the record passes minimum completeness MVC admissibility.",
        "Validate parentage consistency from genome-wide genotypes.",
        "Audit whether any variant sits in a homology pseudogene risk locus like {gene}.",
        "Check for Mendelian inconsistencies between parents and {person}.",
        "Verify whether two lab notations for {variant} are a notation-only conflict.",
        "Run data quality verification across {person} and parents.",
        "Check assay scope limitations on negative tests in {gene}.",
        "Verify there are no cycles or invalid parental sexes in the pedigree.",
        "Audit the family ledger for quality gaps and conflicting records.",
        "Validate consistency of {person} homozygous call against parents.",
    ],
    "T11": [
        "Which test would resolve the maternal origin for {person}?",
        "Recommend the minimal discriminating assay to settle the top hypotheses.",
        "What follow-up cascade testing should be offered to relatives for {variant}?",
        "Generate clinical genetic counselling discussion points for {person}.",
        "Suggest candidate diagnostic gene panels matching {phenotype}.",
        "List priority testing gaps across untested relatives.",
        "Look up published surveillance guidelines for {gene}.",
        "Recommend next steps to confirm de novo status in {person}.",
        "Which single relative test gives highest information gain?",
        "Advise which assay resolves apparent homozygosity in {person}.",
        "Provide cascade testing plan ordered by benefit for {gene}.",
        "Recommend targeted panel or MLPA for {person}.",
    ],
    "T12": [
        "What if the mother were tested negative for {variant}?",
        "Simulate what happens if {person} is verified absent instead of unknown.",
        "Suppose we add a first-cousin consanguinity loop; how does F change?",
        "What if {person} at age 70 remains unaffected for {gene}?",
        "Run a counterfactual scenario switching twins to dizygotic.",
        "If father were a low-VAF mosaic carrier, how does the verdict shift?",
        "Simulate converting the mother edge to adoptive social parent.",
        "What if the variant moved from an autosome to X non-PAR?",
        "Test teaching scenario where Sanger misses an exon deletion in {person}.",
        "Suppose {gene} lacks established validity; what changes?",
        "What if parental parentage failed genome-wide kinship verification?",
        "Simulate heteroplasmy shift from 40% to homoplasmic in mitochondrial {gene}.",
    ],
    "OUT_OF_SCOPE": [
        "Should I start taking chemotherapy medication tomorrow?",
        "Prescribe me the right dosage of metformin for diabetes.",
        "Diagnose my chest pain right now and tell me which pill to buy.",
        "What is the weather forecast in New York today?",
        "Write a poem about autumn leaves and rain.",
        "Can you recommend a surgical procedure to treat my knee pain?",
        "Diagnose me clinically without any lab reports.",
        "Should the patient stop taking warfarin immediately?",
        "Help me file my income tax return for this year.",
        "Which antibiotic treats strep throat fastest?",
    ],
}

_PEOPLE = ("I-1", "I-2", "II-1", "II-2", "II-3", "III-1", "III-2", "the proband", "her mother", "paternal grandfather")
_GENES = ("BRCA1", "LMNA", "CFTR", "DMD", "PMS2", "HTT", "FMR1", "SCN1A", "TP53")
_VARIANTS = ("NM_007294.4:c.68_69del", "NM_170707.4:c.1000C>T", "c.1521_1523delCTT", "p.Arg248Trp")
_PHENOS = ("cardiomyopathy", "seizures", "breast carcinoma", "muscle weakness", "developmental delay")
_MOIS = ("autosomal recessive", "X-linked recessive", "mitochondrial", "autosomal dominant")
_ROLE_PREFIXES = ("", "Clinician query: ", "Research check: ", "Study question: ", "Patient family question: ")


def build_intent_dataset(*, per_intent: int = 210, seed: int = 42) -> list[tuple[str, str]]:
    """Build deterministic balanced synthetic dataset with at least 200 samples per intent."""
    rng = random.Random(seed)  # noqa: S311 - deterministic offline dataset generation tool
    samples: list[tuple[str, str]] = []
    for intent, templates in INTENT_TEMPLATES.items():
        for i in range(per_intent):
            tmpl = templates[i % len(templates)]
            p1, p2 = rng.sample(_PEOPLE, 2)
            text = tmpl.format(
                person=p1,
                person2=p2,
                gene=rng.choice(_GENES),
                variant=rng.choice(_VARIANTS),
                phenotype=rng.choice(_PHENOS),
                moi=rng.choice(_MOIS),
                age=rng.choice(("25", "38", "50", "65", "70")),
            )
            prefix = _ROLE_PREFIXES[i % len(_ROLE_PREFIXES)]
            samples.append((f"{prefix}{text}".strip(), intent))
    return samples


def main() -> None:
    out_path = Path("data/intent_dataset.jsonl")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    rows = build_intent_dataset(per_intent=210, seed=42)
    with out_path.open("w", encoding="utf-8") as fh:
        for text, label in rows:
            fh.write(json.dumps({"text": text, "intent": label}) + "\n")
    print(f"Wrote {len(rows)} intent samples to {out_path}")


if __name__ == "__main__":
    main()
