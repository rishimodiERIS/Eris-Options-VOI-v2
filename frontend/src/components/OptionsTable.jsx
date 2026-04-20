import React, { useState } from "react";

function fmtN(v) {
  if (!v && v !== 0) return "";
  if (v === 0) return "";
  return Number(v).toLocaleString();
}
function fmtNZ(v) {
  if (v === null || v === undefined) return "";
  return Number(v).toLocaleString();
}
function fmtPrice(v) {
  if (v === null || v === undefined) return "";
  return Number(v).toFixed(3);
}
function fmtPrice4(v) {
  if (v === null || v === undefined) return "";
  return Number(v).toFixed(4);
}
function fmtDelta(v) {
  if (v === null || v === undefined) return "";
  return Number(v).toFixed(3);
}
function fmtBpOtm(v) {
  if (v === null || v === undefined) return "";
  if (v === 0) return "";
  return Number(v).toFixed(1);
}
function fmtGreek(v) {
  if (v === null || v === undefined) return "";
  return Number(v).toFixed(4);
}
function isPos(chg) {
  return chg && String(chg).trim().startsWith("+");
}

// New column order:
// 0 Trades | 1 Volume | 2 Open Int | 3 OI Chg ‖ 4 Settle | 5 BP OTM | 6 Delta
// 7 Strike
// 8 Delta | 9 BP OTM | 10 Settle ‖ 11 Trades | 12 Volume | 13 Open Int | 14 OI Chg
const COL_W = [54, 72, 78, 72, 70, 58, 54, 82, 54, 58, 70, 54, 72, 78, 72];

function StrikeCells({ s, isExpanded, onClick }) {
  const callITM = s.atm_index < 0;
  const putITM  = s.atm_index > 0;
  const cHasData = s.calls.oi > 0 || s.calls.volume > 0;
  const pHasData = s.puts.oi  > 0 || s.puts.volume  > 0;

  return (
    <>
      {/* ── CALL SIDE (activity → divider → pricing) ── */}
      <td className={`cell-right${callITM ? " itm" : ""}`}>{s.calls.trades > 0 ? s.calls.trades : ""}</td>
      <td className={`cell-right${callITM ? " itm" : ""}`}>{fmtN(s.calls.volume)}</td>
      <td className={`cell-right${callITM ? " itm" : ""}`}>{fmtNZ(s.calls.oi)}</td>
      <td className={`cell-right divider-right${callITM ? " itm" : ""} ${isPos(s.calls.oi_net_chg) ? "positive" : ""}`}>
        {s.calls.oi ? s.calls.oi_net_chg : ""}
      </td>
      <td className={`cell-right${callITM ? " itm" : ""}`}>{cHasData ? fmtPrice(s.calls.settlement) : ""}</td>
      <td className={`cell-right${callITM ? " itm" : ""}`}>{!callITM ? fmtBpOtm(s.calls.otm_bp) : ""}</td>
      <td className={`cell-right${callITM ? " itm" : ""}`}>{cHasData ? fmtDelta(s.calls.delta) : ""}</td>

      {/* ── STRIKE (clickable) ── */}
      <td
        className={`strike-cell strike-clickable${s.is_atm ? " atm-strike" : ""}${isExpanded ? " strike-active" : ""}`}
        data-testid={`strike-price-${s.strike}`}
        onClick={onClick}
      >
        {Number(s.strike).toFixed(3)}
      </td>

      {/* ── PUT SIDE (pricing → divider → activity) — same-side ordering, NOT mirrored ── */}
      <td className={`cell-right${putITM ? " itm" : ""}`}>{pHasData ? fmtDelta(s.puts.delta) : ""}</td>
      <td className={`cell-right${putITM ? " itm" : ""}`}>{!putITM ? fmtBpOtm(s.puts.otm_bp) : ""}</td>
      <td className={`cell-right divider-right${putITM ? " itm" : ""}`}>{pHasData ? fmtPrice(s.puts.settlement) : ""}</td>
      <td className={`cell-right${putITM ? " itm" : ""}`}>{s.puts.trades > 0 ? s.puts.trades : ""}</td>
      <td className={`cell-right${putITM ? " itm" : ""}`}>{fmtN(s.puts.volume)}</td>
      <td className={`cell-right${putITM ? " itm" : ""}`}>{fmtNZ(s.puts.oi)}</td>
      <td className={`cell-right${putITM ? " itm" : ""} ${isPos(s.puts.oi_net_chg) ? "positive" : ""}`}>
        {s.puts.oi ? s.puts.oi_net_chg : ""}
      </td>
    </>
  );
}

// Strike detail rolldown — rendered as full-span row beneath clicked strike
function StrikeDetailRow({ s }) {
  return (
    <tr className="strike-detail-row" data-testid={`strike-detail-${s.strike}`}>
      <td colSpan={15} className="strike-detail-cell">
        <div className="detail-wrap">
          {/* Header strip — STRIKE pill only (CALL/PUT titles go above each panel) */}
          <div className="detail-header">
            <span className="detail-strike-pill">STRIKE {Number(s.strike).toFixed(3)}</span>
          </div>

          <div className="detail-grid">
            {/* CALL column */}
            <div className="detail-col detail-col-call">
              <div className="detail-panel-title call-panel-title">CALL</div>
              <div className="detail-panel-body">
                <div className="detail-section">
                  <div className="detail-section-title">Details</div>
                  <div className="detail-row"><span className="detail-k">Bbg Code</span><span className="detail-v">{s.calls.bbg_code || "—"}</span></div>
                  <div className="detail-row"><span className="detail-k">ITC Code</span><span className="detail-v">{s.calls.itc_code || "—"}</span></div>
                </div>

                <div className="detail-section">
                  <div className="detail-section-title">Price</div>
                  <div className="detail-row"><span className="detail-k">Bid</span><span className="detail-v">{fmtPrice4(s.calls.bid)}</span></div>
                  <div className="detail-row"><span className="detail-k">Ask</span><span className="detail-v">{fmtPrice4(s.calls.ask)}</span></div>
                  <div className="detail-row"><span className="detail-k">Theo</span><span className="detail-v">{fmtPrice4(s.calls.theo)}</span></div>
                  <div className="detail-row"><span className="detail-k">Bid-Ask Spread</span><span className="detail-v">{fmtPrice4(s.calls.spread)}</span></div>
                </div>

                <div className="detail-section">
                  <div className="detail-section-title">Greeks</div>
                  <div className="detail-row"><span className="detail-k">Delta</span><span className="detail-v">{fmtDelta(s.calls.delta)}</span></div>
                  <div className="detail-row"><span className="detail-k">Gamma</span><span className="detail-v">{fmtGreek(s.calls.gamma)}</span></div>
                  <div className="detail-row"><span className="detail-k">Vega</span><span className="detail-v">{fmtGreek(s.calls.vega)}</span></div>
                </div>
              </div>
            </div>

            {/* PUT column */}
            <div className="detail-col detail-col-put">
              <div className="detail-panel-title put-panel-title">PUT</div>
              <div className="detail-panel-body">
                <div className="detail-section">
                  <div className="detail-section-title">Details</div>
                  <div className="detail-row"><span className="detail-k">Bbg Code</span><span className="detail-v">{s.puts.bbg_code || "—"}</span></div>
                  <div className="detail-row"><span className="detail-k">ITC Code</span><span className="detail-v">{s.puts.itc_code || "—"}</span></div>
                </div>

                <div className="detail-section">
                  <div className="detail-section-title">Price</div>
                  <div className="detail-row"><span className="detail-k">Bid</span><span className="detail-v">{fmtPrice4(s.puts.bid)}</span></div>
                  <div className="detail-row"><span className="detail-k">Ask</span><span className="detail-v">{fmtPrice4(s.puts.ask)}</span></div>
                  <div className="detail-row"><span className="detail-k">Theo</span><span className="detail-v">{fmtPrice4(s.puts.theo)}</span></div>
                  <div className="detail-row"><span className="detail-k">Bid-Ask Spread</span><span className="detail-v">{fmtPrice4(s.puts.spread)}</span></div>
                </div>

                <div className="detail-section">
                  <div className="detail-section-title">Greeks</div>
                  <div className="detail-row"><span className="detail-k">Delta</span><span className="detail-v">{fmtDelta(s.puts.delta)}</span></div>
                  <div className="detail-row"><span className="detail-k">Gamma</span><span className="detail-v">{fmtGreek(s.puts.gamma)}</span></div>
                  <div className="detail-row"><span className="detail-k">Vega</span><span className="detail-v">{fmtGreek(s.puts.vega)}</span></div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </td>
    </tr>
  );
}

// Inline CALLS/STRIKE/PUTS + sub-headers
function InlineHeaders() {
  // Divider classes line up with .divider-right on data cells
  const callHeaders = [
    { label: "Trades",   cls: "" },
    { label: "Volume",   cls: "" },
    { label: "Open Int", cls: "" },
    { label: "OI Chg",   cls: "divider-right" },
    { label: "Settle",   cls: "" },
    { label: "OTM BP",   cls: "" },
    { label: "Delta",    cls: "" },
  ];
  const putHeaders = [
    { label: "Delta",    cls: "" },
    { label: "OTM BP",   cls: "" },
    { label: "Settle",   cls: "divider-right" },
    { label: "Trades",   cls: "" },
    { label: "Volume",   cls: "" },
    { label: "Open Int", cls: "" },
    { label: "OI Chg",   cls: "" },
  ];
  return (
    <>
      <tr className="options-thead-row1">
        <td colSpan={7} className="opt-side-header calls-header">CALLS</td>
        <td className="opt-strike-header">STRIKE</td>
        <td colSpan={7} className="opt-side-header puts-header">PUTS</td>
      </tr>
      <tr className="options-thead-row2">
        {callHeaders.map((h, i) => <td key={`c${i}`} className={`opt-col-header ${h.cls}`}>{h.label}</td>)}
        <td className="opt-col-header opt-strike-subheader">Price</td>
        {putHeaders.map((h, i) => <td key={`p${i}`} className={`opt-col-header ${h.cls}`}>{h.label}</td>)}
      </tr>
    </>
  );
}

export default function OptionsTable({ data, tradeDate }) {
  const [expandedExpiries, setExpandedExpiries] = useState({});
  const [showAllStrikes,   setShowAllStrikes]   = useState({});
  // One active strike per expiry — clicking another auto-closes previous
  const [activeStrike,     setActiveStrike]     = useState({});

  if (!data?.products) return null;

  const toggleExpiry  = (n) => setExpandedExpiries((p) => ({ ...p, [n]: !p[n] }));
  const toggleShowAll = (n) => setShowAllStrikes((p) => ({ ...p, [n]: !p[n] }));
  const toggleStrike  = (expName, strike) =>
    setActiveStrike((p) => ({ ...p, [expName]: p[expName] === strike ? null : strike }));

  const grand = (data.products || []).reduce(
    (acc, p) =>
      (p.expiries || []).reduce(
        (a, e) => ({ trades: a.trades + e.total_trades, volume: a.volume + e.total_volume, oi: a.oi + e.total_oi }),
        acc
      ),
    { trades: 0, volume: 0, oi: 0 }
  );

  return (
    <div className="options-wrap" data-testid="options-table-wrap">
      <table
        className="options-table"
        data-testid="options-table"
        style={{ tableLayout: "fixed", width: "100%" }}
      >
        <colgroup>
          {COL_W.map((w, i) => <col key={i} style={{ width: `${w}px` }} />)}
        </colgroup>

        <tbody>
          {data.products.map((product) => (
            <React.Fragment key={product.tenor}>

              {/* ── Tenor label row ── */}
              <tr className="tenor-label-row" data-testid={`tenor-label-${product.tenor}`}>
                <td colSpan={15} className="tenor-label-cell">
                  <span className="und-label">
                    {product.tenor} Eris options &mdash; {product.product_code}
                  </span>
                </td>
              </tr>

              {product.expiries.map((expiry) => {
                const isExp   = !!expandedExpiries[expiry.name];
                const showAll = !!showAllStrikes[expiry.name];
                const defaultStrikes = expiry.strikes.filter((s) => s.is_default_visible);
                const active  = activeStrike[expiry.name];

                return (
                  <React.Fragment key={expiry.name}>

                    {/* Blue expiry row */}
                    <tr
                      className="expiry-row"
                      data-testid={`expiry-row-${expiry.name}`}
                      onClick={() => toggleExpiry(expiry.name)}
                      style={{ cursor: "pointer" }}
                    >
                      <td colSpan={15} className="expiry-full-cell">
                        <div className="expiry-content">
                        <button
                          className="expiry-toggle"
                          data-testid={`expiry-toggle-${expiry.name}`}
                          onClick={(e) => { e.stopPropagation(); toggleExpiry(expiry.name); }}
                          aria-expanded={isExp}
                        >
                          {isExp ? "−" : "+"}
                        </button>
                        <span className="expiry-name">{expiry.name}</span>
                        <span className="expiry-totals">
                          <span className="expiry-metric">Trades:&nbsp;<strong>{Number(expiry.total_trades).toLocaleString()}</strong></span>
                          <span className="expiry-metric">Volume:&nbsp;<strong>{Number(expiry.total_volume).toLocaleString()}</strong></span>
                          <span className="expiry-metric">Open Int:&nbsp;<strong>{Number(expiry.total_oi).toLocaleString()}</strong></span>
                          <span className={`expiry-metric ${isPos(expiry.total_oi_net_chg) ? "positive" : ""}`}>
                            OI Chg:&nbsp;<strong>{expiry.total_oi_net_chg}</strong>
                          </span>
                        </span>
                        </div>
                      </td>
                    </tr>

                    {isExp && (
                      <>
                        {/* Underlying details */}
                        <tr className="underlying-row" data-testid={`underlying-${product.tenor}`}>
                          <td colSpan={15} className="underlying-cell">
                            <span className="und-item">Underlying:&nbsp;<strong>{expiry.underlying_code}</strong></span>
                            <span className="und-sep">|</span>
                            <span className="und-item">Settlement:&nbsp;<strong>{Number(expiry.underlying_settlement).toFixed(4)}</strong></span>
                            {expiry.underlying_volume != null && (
                              <><span className="und-sep">|</span>
                              <span className="und-item">Volume:&nbsp;<strong>{Number(expiry.underlying_volume).toLocaleString()}</strong></span></>
                            )}
                            {expiry.underlying_oi != null && (
                              <><span className="und-sep">|</span>
                              <span className="und-item">Open Int:&nbsp;<strong>{Number(expiry.underlying_oi).toLocaleString()}</strong></span></>
                            )}
                          </td>
                        </tr>

                        <InlineHeaders />

                        {/* MODE A: 5 default strikes */}
                        {!showAll && defaultStrikes.map((s) => (
                          <React.Fragment key={s.strike}>
                            <tr
                              className={`strike-row${s.is_atm ? " atm-row" : ""}${active === s.strike ? " strike-row-active" : ""}`}
                              data-testid={`strike-row-${s.strike}`}
                            >
                              <StrikeCells
                                s={s}
                                isExpanded={active === s.strike}
                                onClick={(e) => { e.stopPropagation(); toggleStrike(expiry.name, s.strike); }}
                              />
                            </tr>
                            {active === s.strike && <StrikeDetailRow s={s} />}
                          </React.Fragment>
                        ))}

                        {/* MODE B: scroll-all */}
                        {showAll && (
                          <tr className="scroll-container-row" data-testid={`scroll-row-${expiry.name}`}>
                            <td colSpan={15} style={{ padding: 0 }}>
                              <div className="strike-scroller" data-testid={`strike-scroller-${expiry.name}`}>
                                <table className="strike-inner-table" style={{ tableLayout: "fixed", width: "100%", borderCollapse: "collapse" }}>
                                  <colgroup>
                                    {COL_W.map((w, i) => <col key={i} style={{ width: `${w}px` }} />)}
                                  </colgroup>
                                  <tbody>
                                    {expiry.strikes.map((s) => (
                                      <React.Fragment key={s.strike}>
                                        <tr
                                          className={`strike-row${s.is_atm ? " atm-row" : ""}${active === s.strike ? " strike-row-active" : ""}`}
                                          data-testid={`scroll-strike-${s.strike}`}
                                        >
                                          <StrikeCells
                                            s={s}
                                            isExpanded={active === s.strike}
                                            onClick={(e) => { e.stopPropagation(); toggleStrike(expiry.name, s.strike); }}
                                          />
                                        </tr>
                                        {active === s.strike && <StrikeDetailRow s={s} />}
                                      </React.Fragment>
                                    ))}
                                  </tbody>
                                </table>
                              </div>
                            </td>
                          </tr>
                        )}

                        <tr className="show-all-row" data-testid={`show-all-row-${expiry.name}`}>
                          <td colSpan={15} className="show-all-cell">
                            <button
                              className="show-all-btn"
                              data-testid={`show-all-btn-${expiry.name}`}
                              onClick={() => toggleShowAll(expiry.name)}
                            >
                              {showAll
                                ? "▲ Show Default (5 Strikes)"
                                : `▼ Show All ${expiry.strikes.length} Strikes`}
                            </button>
                          </td>
                        </tr>
                      </>
                    )}
                  </React.Fragment>
                );
              })}
            </React.Fragment>
          ))}

          {/* Grand totals */}
          <tr className="options-total-row" data-testid="options-grand-total">
            <td colSpan={15} className="options-total-cell">
              <div className="total-content">
                <span className="total-label">Total (All Options)</span>
                <span className="total-metric">Trades:&nbsp;<strong>{Number(grand.trades).toLocaleString()}</strong></span>
                <span className="total-metric">Volume:&nbsp;<strong>{Number(grand.volume).toLocaleString()}</strong></span>
                <span className="total-metric">Open Int:&nbsp;<strong>{Number(grand.oi).toLocaleString()}</strong></span>
              </div>
            </td>
          </tr>
        </tbody>
      </table>

      <div className="data-source-note" data-testid="options-source-note">
        Options data is simulated. Shaded cells = In-The-Money.
        Click <strong>+</strong> to expand an expiry. Click any <strong>strike price</strong> to view Details / Price / Greeks.
      </div>
    </div>
  );
}
