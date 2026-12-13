import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

// Presentation metadata only. Canonical bodies and numerical artifacts stay in
// research/. Decisions, counts and execution dates are read from saved outputs.
const hypothesisPath = 'research/hypotheses/2026-12-12-cd38-bulk-marker-adjustment.md';
const laterSources = [
  'https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE291420',
  'https://doi.org/10.1111/acel.70357',
];
export const analysisReports = Object.freeze([{
  slug: 'oh-0002',
  id: 'OH-0002-report',
  hypothesis: 'OH-0002',
  title: 'Liver Cd38 RNA: an executed association assessment',
  description: 'Three recorded outcomes: a normalization stop, an inconclusive exploratory follow-up and a measurement-provisional contrary repeat.',
  date: '2026-12-12',
  updated: '2026-12-12',
  status: 'draft',
  analysisOutcome: 'inconclusive',
  evidenceRole: 'association_assessment',
  roleLabel: 'Association assessment',
  scopeNote: 'The original normalization stop, post-QC exploration and measurement-provisional repeat have separate outcomes. No coefficients are pooled and no biological mechanism is established.',
  tags: ['aging', 'CD38', 'bulk-RNA', 'liver', 'reproducibility'],
  sources: [
    'https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE132040',
    'https://doi.org/10.1038/s41586-020-2499-y',
    'https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE291420',
    'https://doi.org/10.1111/acel.70357',
  ],
  sourcePath: 'research/analyses/OH-0002/report.md',
  hypothesisPath,
  artifacts: [
    { label: 'v0.1 AI implementation review', path: 'research/notes/OH-0002-code-review.md' },
    { label: 'Figure hashes and provenance', path: 'research/analyses/OH-0002/figure-provenance.json' },
  ],
}, {
  slug: 'oh-0002/normalization-robustness',
  id: 'OH-0002-normalization-robustness',
  hypothesis: 'OH-0002',
  title: 'Cd38 relative expression: a fixed exploratory diagnostic',
  description: 'A fixed transcript contrast reuses the GSE291420 cohort. The negative result is exploratory and retains unresolved measurement provenance.',
  evidenceRole: 'post_outcome_exploratory_diagnostic',
  roleLabel: 'Exploratory diagnostic',
  scopeNote: 'This post-outcome diagnostic reuses the same animals. It is not confirmatory evidence or an independent replication, and it does not resolve the supplied values’ processing or normalization.',
  sourcePath: 'research/analyses/OH-0002/normalization-robustness/report.md',
  resultPath: 'research/analyses/OH-0002/normalization-robustness/results.json',
  executionPath: 'research/analyses/OH-0002/normalization-robustness/execution.json',
  hypothesisPath,
  tags: ['aging', 'CD38', 'relative-expression', 'exploratory', 'reproducibility'],
  sources: laterSources,
  artifacts: [
    { label: 'Frozen plan', path: 'research/analyses/OH-0002/normalization-robustness/plan.md' },
    { label: 'Machine-readable protocol', path: 'research/analyses/OH-0002/normalization-robustness/protocol.json' },
    { label: 'Recorded results', path: 'research/analyses/OH-0002/normalization-robustness/results.json' },
    { label: 'Execution and input hashes', path: 'research/analyses/OH-0002/normalization-robustness/execution.json' },
    { label: 'Separate AI arithmetic review', path: 'research/notes/2026-12-12-OH-0002-ratio-diagnostic-review.md' },
  ],
}, {
  slug: 'oh-0002/measurement-audit',
  id: 'OH-0002-measurement-audit',
  hypothesis: 'OH-0002',
  title: 'GSE291420 and Table S1: a representation audit',
  description: 'The complete matrices agree by direct identity at the frozen tolerance, while the proposed log2(1 + GEO) mapping fails. The processing and caption conflict remains unresolved.',
  evidenceRole: 'post_outcome_source_audit',
  roleLabel: 'Source representation audit',
  scopeNote: 'This audit compares two representations of the same data. It fits no age model and supplies no independent biological replication. Numerical identity does not verify the normalization pipeline or establish raw counts.',
  sourcePath: 'research/analyses/OH-0002/measurement-audit/report.md',
  resultPath: 'research/analyses/OH-0002/measurement-audit/results.json',
  executionPath: 'research/analyses/OH-0002/measurement-audit/execution.json',
  hypothesisPath,
  tags: ['measurement', 'provenance', 'bulk-RNA', 'source-audit', 'reproducibility'],
  sources: [...laterSources, 'https://www.ebi.ac.uk/biostudies/api/v1/studies/S-EPMC12783705'],
  artifacts: [
    { label: 'Frozen audit plan', path: 'research/analyses/OH-0002/measurement-audit/plan.md' },
    { label: 'Machine-readable protocol', path: 'research/analyses/OH-0002/measurement-audit/protocol.json' },
    { label: 'Recorded comparisons', path: 'research/analyses/OH-0002/measurement-audit/results.json' },
    { label: 'Execution and source hashes', path: 'research/analyses/OH-0002/measurement-audit/execution.json' },
    { label: 'Source provenance note', path: 'research/notes/2026-12-12-gse291420-measurement-provenance.md' },
  ],
}, {
  slug: 'oh-0002/gse314817-descriptive',
  id: 'OH-0002-gse314817-descriptive',
  hypothesis: 'OH-0002',
  title: 'GSE314817: an executed count-validation stop',
  description: 'The supplied matrix fails the frozen integer-count gate before any age model is fitted. The 51-animal metadata and collection-day limits are retained.',
  evidenceRole: 'independent_age_collection_cohort_description',
  roleLabel: 'Descriptive cohort check',
  scopeNote: 'This independently collected cohort fails the stricter age/collection-day screen. Input validation stopped before normalization or fitting; no age coefficients were estimated. The separate count-format amendment preserves this original stop.',
  sourcePath: 'research/analyses/OH-0002/gse314817-descriptive/report.md',
  resultPath: 'research/analyses/OH-0002/gse314817-descriptive/results.json',
  executionPath: 'research/analyses/OH-0002/gse314817-descriptive/execution.json',
  hypothesisPath,
  tags: ['aging', 'CD38', 'bulk-RNA', 'descriptive', 'reproducibility'],
  sources: [
    'https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE314817',
    'https://doi.org/10.1126/sciadv.ady8401',
    'https://doi.org/10.5281/zenodo.18190271',
  ],
  artifacts: [
    { label: 'Frozen descriptive plan', path: 'research/analyses/OH-0002/gse314817-descriptive/plan.md' },
    { label: 'Machine-readable protocol', path: 'research/analyses/OH-0002/gse314817-descriptive/protocol.json' },
    { label: 'Verified animal map', path: 'research/analyses/OH-0002/gse314817-descriptive/samples.csv' },
    { label: 'All model records', path: 'research/analyses/OH-0002/gse314817-descriptive/results.json' },
    { label: 'Execution and source hashes', path: 'research/analyses/OH-0002/gse314817-descriptive/execution.json' },
    { label: 'Strict metadata screen', path: 'research/notes/2026-12-13-independent-cohort-screen.md' },
    { label: 'Separate numerical review', path: 'research/notes/2026-12-13-gse314817-descriptive-numerical-review.md' },
  ],
}, {
  slug: 'oh-0002/gse314817-fractional-descriptive',
  id: 'OH-0002-gse314817-fractional-descriptive',
  hypothesis: 'OH-0002',
  title: 'GSE314817: positive descriptive directions after a format amendment',
  description: 'All 14 fixed age coefficients are positive after a public pre-target count-format amendment. Age/collection confounding, the original input stop and earlier contrary results remain visible.',
  evidenceRole: 'independent_age_collection_cohort_description',
  roleLabel: 'Amended descriptive cohort check',
  scopeNote: 'This pre-target format amendment reuses the 51 animals from the preserved v1 input stop. Age and collection cohort cannot be separated. Point estimates and deletion ranges are descriptive; exact upstream read-assignment settings remain unverified.',
  sourcePath: 'research/analyses/OH-0002/gse314817-fractional-descriptive/report.md',
  resultPath: 'research/analyses/OH-0002/gse314817-fractional-descriptive/results.json',
  executionPath: 'research/analyses/OH-0002/gse314817-fractional-descriptive/execution.json',
  hypothesisPath,
  tags: ['aging', 'CD38', 'count-estimates', 'descriptive', 'reproducibility'],
  sources: [
    'https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE314817',
    'https://doi.org/10.1126/sciadv.ady8401',
    'https://doi.org/10.5281/zenodo.18190271',
    'https://qiagen.my.salesforce-sites.com/KnowledgeBase/KnowledgeNavigatorPage?categoryName=BioX&id=kA4Sc0000000Pb7KAE',
  ],
  artifacts: [
    { label: 'Public pre-target amendment', path: 'research/analyses/OH-0002/gse314817-fractional-descriptive/plan.md' },
    { label: 'Machine-readable protocol', path: 'research/analyses/OH-0002/gse314817-fractional-descriptive/protocol.json' },
    { label: 'Preserved v1 input-stop report', path: 'research/analyses/OH-0002/gse314817-descriptive/report.md' },
    { label: 'Verified animal map', path: 'research/analyses/OH-0002/gse314817-descriptive/samples.csv' },
    { label: 'All model records and decimal accounting', path: 'research/analyses/OH-0002/gse314817-fractional-descriptive/results.json' },
    { label: 'Execution and source hashes', path: 'research/analyses/OH-0002/gse314817-fractional-descriptive/execution.json' },
    { label: 'Pre-freeze review', path: 'research/analyses/OH-0002/gse314817-fractional-descriptive/review/pre_freeze_review.md' },
    { label: 'Separate numerical review', path: 'research/notes/2026-12-13-gse314817-fractional-descriptive-review.md' },
  ],
}]);

export const analysisReport = analysisReports[0];

export function getAnalysisReport(slug) {
  const report = analysisReports.find(item => item.slug === slug);
  if (!report) throw new Error(`Unregistered canonical report: ${slug}`);
  return report;
}

const originalFigureProvenance = 'research/analyses/OH-0002/figure-provenance.json';
export const analysisFigures = Object.freeze([
  { source: 'research/analyses/OH-0002/library-depth.png', route: 'figures/oh-0002/library-depth.png', width: 1908, height: 1044, reportSlug: 'oh-0002', provenancePath: originalFigureProvenance },
  { source: 'research/analyses/OH-0002/qc-followup/association.png', route: 'figures/oh-0002/qc-followup/association.png', width: 2556, height: 1404, reportSlug: 'oh-0002', provenancePath: originalFigureProvenance },
  { source: 'research/analyses/OH-0002/replication/association.png', route: 'figures/oh-0002/replication/association.png', width: 2556, height: 1404, reportSlug: 'oh-0002', provenancePath: originalFigureProvenance },
  { source: 'research/analyses/OH-0002/gse314817-fractional-descriptive/descriptive.png', route: 'figures/oh-0002/gse314817-fractional-descriptive/descriptive.png', width: 2400, height: 1200, reportSlug: 'oh-0002/gse314817-fractional-descriptive', provenancePath: 'research/analyses/OH-0002/gse314817-fractional-descriptive/figure-provenance.json' },
]);

const cases = [
  { id: 'original', dataset: 'GSE132040', role: 'original-primary', label: 'Original frozen analysis', source: 'research/analyses/OH-0002/results.json' },
  { id: 'qc-followup', dataset: 'GSE132040', role: 'post-qc-exploratory', label: 'Post-QC exploratory follow-up', source: 'research/analyses/OH-0002/qc-followup/results.json' },
  { id: 'replication', dataset: 'GSE291420', role: 'measurement-provisional', label: 'Supplied-value directional repeat', source: 'research/analyses/OH-0002/replication/results.json' },
];

function sourceRoot() {
  // Vite fixes the repository root before bundling. Node verification uses the
  // unbundled module location, so neither path depends on a server's working dir.
  return typeof __OPENHYPOTHESIS_REPOSITORY_ROOT__ === 'string'
    ? __OPENHYPOTHESIS_REPOSITORY_ROOT__
    : fileURLToPath(new URL('../../', import.meta.url));
}

function readSource(relative) {
  return readFileSync(path.join(sourceRoot(), relative));
}

function readJson(relative) {
  return JSON.parse(readSource(relative).toString('utf8'));
}

export function reportFigures(slug) {
  getAnalysisReport(slug);
  return analysisFigures.filter(item => item.reportSlug === slug);
}

export function readAnalysisMetadata(slug) {
  const report = getAnalysisReport(slug);
  const execution = report.executionPath ? readJson(report.executionPath) : null;
  const recordedDate = execution ? (execution.executed_at_utc ?? execution.completed_at_utc).slice(0, 10) : report.date;
  return {
    id: report.id, title: report.title, description: report.description,
    date: recordedDate, updated: recordedDate, status: 'draft',
    analysisOutcome: report.analysisOutcome ?? readAnalysisCases(slug)[0].outcome,
    evidenceRole: report.evidenceRole, roleLabel: report.roleLabel, scopeNote: report.scopeNote,
    tags: report.tags, sources: report.sources,
  };
}

/** A compact view of saved outcomes, not a new analysis or a copied result set. */
export function readAnalysisCases(slug = analysisReport.slug) {
  const report = getAnalysisReport(slug);
  if (report.evidenceRole === 'independent_age_collection_cohort_description') {
    const resultPath = report.resultPath;
    if (!resultPath) throw new Error('Descriptive result path is required.');
    const result = readJson(resultPath);
    const amended = report.id === 'OH-0002-gse314817-fractional-descriptive';
    const expectedId = amended ? 'OH-0002-GSE314817-fractional-descriptive-v1.1' : 'OH-0002-GSE314817-descriptive-v1.0';
    const expectedMeasurement = amended ? 'symbol_aggregated_supplied_count_estimates' : 'symbol_aggregated_supplied_raw_counts';
    if (result.analysis_id !== expectedId ||
        result.evidence_role !== report.evidenceRole || result.confirmatory_evidence !== false ||
        result.strict_cohort_screen_passed !== false || result.age_collection_day_separable !== false ||
        result.inferential_intervals_or_p_values !== false || result.upstream_feature_export_identity_verified !== false ||
        result.measurement !== expectedMeasurement || result.expected_model_records !== 14 ||
        (amended && (result.is_new_cohort_relative_to_parent !== false ||
          result.upstream_assignment_parameters_verified !== false ||
          result.count_availability_comparison !== 'exact_aggregated_decimal'))) {
      throw new Error('The descriptive display requires its saved count, design and nonconfirmatory boundaries.');
    }
    return [{
      id: 'age-collection-cohort-description', dataset: result.dataset, role: result.evidence_role,
      label: result.completed_model_fits === 0 ? 'Input gate; no model estimates' : 'Two fixed descriptive models', source: resultPath,
      sampleCount: result.sample_count, outcome: result.classification,
      outcomeLabel: result.classification.replaceAll('_', ' '), reason: result.classification_reason,
      confirmatoryEvidence: false, strictCohortScreenPassed: false, ageCollectionDaySeparable: false,
      inferentialIntervalsOrPValues: false, measurement: result.measurement,
      completedModelFits: result.completed_model_fits, expectedModelFits: result.expected_model_records,
      inputFailureReason: result.failure_reason ?? null,
      descriptiveModels: Object.entries(result.model_specific_summaries).map(([id, item]) => ({
        id, label: id === 'age_only' ? 'Age / collection cohort' : 'With Adgre1 and Csf1r adjustment',
        estimate: item.full_cohort_age_coefficient_per_12_months,
        direction: item.full_cohort_direction,
        deletionMinimum: item.deletion_age_coefficient_minimum,
        deletionMaximum: item.deletion_age_coefficient_maximum,
        deletionFits: item.completed_deletion_fits,
        sensitivityStatus: item.sensitivity_family_status,
      })),
    }];
  }
  if (report.evidenceRole === 'post_outcome_exploratory_diagnostic') {
    const resultPath = report.resultPath;
    if (!resultPath) throw new Error('Diagnostic result path is required.');
    const result = readJson(resultPath);
    if (result.hypothesis !== report.hypothesis || result.evidence_role !== report.evidenceRole ||
        result.confirmatory_evidence !== false || result.prior_outcomes_known !== true ||
        result.new_independent_dataset !== false || result.measurement_provisional !== true ||
        result.normalization_provenance_resolved !== false || result.independent_raw_count_replication_gate !== 'unresolved') {
      throw new Error('The diagnostic display requires its saved exploratory and unresolved measurement boundaries.');
    }
    return [{
      id: 'fixed-relative-expression', dataset: result.dataset, role: result.evidence_role,
      label: 'Fixed relative-expression contrast', source: resultPath,
      sampleCount: result.sample_count, outcome: result.classification,
      outcomeLabel: result.classification.replaceAll('_', ' '), reason: result.classification_reason,
      confirmatoryEvidence: result.confirmatory_evidence, priorOutcomesKnown: result.prior_outcomes_known,
      newIndependentDataset: result.new_independent_dataset, measurementProvisional: result.measurement_provisional,
      normalizationProvenanceResolved: result.normalization_provenance_resolved,
      rawCountReplication: result.independent_raw_count_replication_gate,
      primaryAgeCoefficient: result.primary_models[0].age_coefficient,
      sensitivityFits: result.completed_sensitivity_fits,
      sensitivityIntervalsIncludingZero: result.sensitivity_models.filter(item => item.age_coefficient &&
        item.age_coefficient.interval_lower <= 0 && item.age_coefficient.interval_upper >= 0).map(item => item.fit_id),
    }];
  }
  if (report.evidenceRole === 'post_outcome_source_audit') {
    const resultPath = report.resultPath;
    if (!resultPath) throw new Error('Source audit result path is required.');
    const result = readJson(resultPath);
    if (result.analysis_id !== 'OH-0002-GSE291420-measurement-audit' || result.post_outcome_source_audit !== true ||
        result.independent_biological_replication !== false || result.age_models_fitted !== 0 || result.ratio_outcomes_computed !== false) {
      throw new Error('The source audit display must preserve its nonbiological, post-outcome role.');
    }
    /** @type {Array<{mapping: string, everyCellPasses: boolean, cellsTested: number, cellsOutsideTolerance: number, maxAbsoluteError: number}>} */
    const comparisons = result.comparisons.map(item => ({
      mapping: item.mapping, everyCellPasses: item.every_cell_passes,
      cellsTested: item.cells_tested, cellsOutsideTolerance: item.cells_outside_tolerance,
      maxAbsoluteError: item.max_absolute_error,
    }));
    return [{
      id: 'source-representation', dataset: 'GSE291420 / Table S1', role: report.evidenceRole,
      label: 'Complete matrix comparison', source: resultPath,
      outcome: result.decision, outcomeLabel: result.decision.replaceAll('_', ' '),
      postOutcomeSourceAudit: result.post_outcome_source_audit,
      independentBiologicalReplication: result.independent_biological_replication,
      ageModelsFitted: result.age_models_fitted,
      geneRows: result.gene_rows, sampleColumns: result.sample_columns, cellCount: result.cell_count,
      comparisons,
    }];
  }
  return cases.map(item => {
    const result = readJson(item.source);
    if (result.hypothesis !== analysisReport.hypothesis || !Number.isSafeInteger(result.sample_count) || result.sample_count < 1 ||
      !['analysis_infeasible', 'conditional_support', 'provisional_directional_support', 'contradiction', 'inconclusive'].includes(result.classification)) {
      throw new Error(`Invalid published analysis summary: ${item.source}`);
    }
    if (item.id === 'qc-followup' && (result.confirmatory_evidence !== false || result.original_primary_outcome !== 'analysis_infeasible')) {
      throw new Error('The exploratory display requires the preserved parent failure and nonconfirmatory evidence role.');
    }
    if (item.id === 'replication' && (result.measurement_provisional !== true || result.independent_raw_count_replication_gate !== 'unresolved')) {
      throw new Error('The repeat display requires its recorded provisional measurement boundary.');
    }
    return {
      ...item,
      sampleCount: result.sample_count,
      outcome: result.classification,
      outcomeLabel: result.classification.replaceAll('_', ' '),
      reason: result.classification_reason,
      ...(item.id === 'qc-followup' ? { confirmatoryEvidence: false } : {}),
      ...(item.id === 'replication' ? { measurementProvisional: true, rawCountReplication: 'unresolved' } : {}),
    };
  });
}

/** Serve only registered PNGs, checking each report's committed provenance. */
export function readAnalysisFigure(route) {
  const figure = analysisFigures.find(item => item.route === route);
  if (!figure) throw new Error(`Unregistered analysis figure: ${route}`);
  const bytes = readSource(figure.source);
  const provenance = readJson(figure.provenancePath);
  const expected = provenance.outputs.find(item => item.path === figure.source);
  const digest = createHash('sha256').update(bytes).digest('hex');
  if (!expected || expected.sha256 !== digest || bytes.subarray(0, 8).toString('hex') !== '89504e470d0a1a0a' ||
      bytes.readUInt32BE(16) !== figure.width || bytes.readUInt32BE(20) !== figure.height) {
    throw new Error(`Analysis figure differs from its recorded hash or dimensions: ${figure.source}`);
  }
  return bytes;
}
