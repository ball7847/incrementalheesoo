'use strict';
// No browser/network access needed. This module only validates and projects
// existing synthetic CLI output; it never certifies original game parity.
(function (root, factory) {
  const api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.StructuralTimelineViewerCore = api;
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  function record(value) {
    return value !== null && typeof value === 'object' && !Array.isArray(value);
  }
  function scalarTime(value) {
    const text = String(value);
    if (!/^(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?$/.test(text)) {
      throw new Error('Invalid nonnegative event game-time value');
    }
    return text;
  }
  function projectReport(report) {
    if (!record(report) || !Array.isArray(report.event_timeline)
        || !record(report.final_state) || !record(report.final_state.balances)) {
      throw new Error('Expected structural scenario JSON report');
    }
    if (report.event_timeline.length > 100000) {
      throw new Error('Event timeline exceeds viewer budget');
    }
    const events = report.event_timeline.map((item, index) => {
      if (!record(item) || typeof item.type !== 'string' || !item.type
          || typeof item.id !== 'string' || !item.id || item.time === undefined) {
        throw new Error('Malformed event at index ' + index);
      }
      return {
        index, time: scalarTime(item.time), type: item.type, id: item.id,
        details: Object.fromEntries(Object.entries(item).filter(
          ([key]) => !['time', 'type', 'id'].includes(key))),
      };
    });
    const checkpoints = report.checkpoint_snapshots || [];
    if (!Array.isArray(checkpoints) || checkpoints.length > 100) {
      throw new Error('Invalid checkpoint snapshots');
    }
    const snapshots = checkpoints.map((snapshot, index) => {
      if (!record(snapshot) || !record(snapshot.state)
          || !record(snapshot.state.balances)) {
        throw new Error('Invalid checkpoint snapshot at index ' + index);
      }
      return {
        time: scalarTime(snapshot.time),
        balances: {...snapshot.state.balances},
        levels: {...(snapshot.state.action_levels || {})},
        milestones: snapshot.state.milestones || [],
        layers: snapshot.state.layers || [],
        resets: {...(snapshot.state.reset_counts || {})},
        eventCount: snapshot.events_so_far,
      };
    });
    const types = [...new Set(events.map(e => e.type))].sort();
    return {
      status: report.status || 'unknown',
      originalParityVerified: report.source_game_parity_verified === true,
      automaticBalanceReady: report.automatic_balance_ready === true,
      duration: report.duration_game_seconds === undefined
        ? 'unknown' : scalarTime(report.duration_game_seconds),
      step: report.step_game_seconds === undefined
        ? 'unknown' : scalarTime(report.step_game_seconds),
      mode: report.evaluation_mode || 'not_reported',
      evaluations: report.tick_evaluations === undefined
        ? null : report.tick_evaluations,
      ticksAvoided: report.fixed_ticks_avoided === undefined
        ? null : report.fixed_ticks_avoided,
      events, types, checkpoints: snapshots,
      finalBalances: {...report.final_state.balances},
      finalLevels: {...(report.final_state.action_levels || {})},
      finalLayers: report.final_state.layers || [],
      finalMilestones: report.final_state.milestones || [],
      resetCounts: {...(report.reset_counts || {})},
    };
  }
  function selectEvents(model, filter) {
    if (filter === 'all') return model.events;
    return model.events.filter(item => item.type === filter);
  }
  return {projectReport, selectEvents};
});
