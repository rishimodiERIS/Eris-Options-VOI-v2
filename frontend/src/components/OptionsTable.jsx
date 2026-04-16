import React, { useState, useMemo } from "react";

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
function fmtDelta(v) {
  if (v === null || v === undefined) return "";
  return Number(v).toFixed(3);
}
function fmtIV(v) {
  if (v === null || v === undefined) return "";
  return Number(v).toFixed(1) + "%";
}
function isPos(chg) {
  return chg && String(chg).trim().startsWith("+");
}

// Shared column widths — applied to BOTH outer thead colgroup and inner strike table colgroup
// so columns line up pixel-perfectly regardless of scroller
const COL_W = [50, 68, 74, 68, 68, 58, 54, 78, 54, 58, 68, 68, 74, 68, 50];

// Renders the 15 <td> cells for one strike row (reused in both flat and scroll modes)
function StrikeCells({ s }) {
  const callITM = s.atm_index < 0;
  const putITM  = s.atm_index > 0;
  const cHasData = s.calls.oi > 0 || s.calls.volume > 0;
  const pHasData = s.puts.oi  > 0 || s.puts.volume  > 0;

  return (
    <>
      {/* ── CALLS side (7 cols) ── */}
      <td className={`cell-right${callITM ? " itm" : ""}`}>{s.calls.trades > 0 ? s.calls.trades : ""}</td>
      <td className={`cell-right${callITM ? " itm" : ""}`}>{fmtN(s.calls.volume)}</td>
      <td className={`cell-right${callITM ? " itm" : ""}`}>{fmtNZ(s.calls.oi)}</td>
      <td className={`cell-right${callITM ? " itm" : ""} ${isPos(s.calls.oi_net_chg) ? "positive" : ""}`}>
        {s.calls.oi ? s.calls.oi_net_chg : ""}
      </td>
      <td className={`cell-right${callITM ? " itm" : ""}`}>{cHasData ? fmtPrice(s.calls.settlement) : ""}</td>
      <td className={`cell-right${callITM ? " itm" : ""}`}>{cHasData ? fmtIV(s.calls.impl_vol) : ""}</td>
      <td className={`cell-right${callITM ? " itm" : ""}`}>{cHasData ? fmtDelta(s.calls.delta) : ""}</td>

      {/* ── STRIKE center ── */}
      <td className={`strike-cell${s.is_atm ? " atm-strike" : ""}`} data-testid={`strike-price-${s.strike}`}>
        {Number(s.strike).toFixed(3)}
      </td>

      {/* ── PUTS side (7 cols, mirror) ── */}
      <td className={`cell-right${putITM ? " itm" : ""}`}>{pHasData ? fmtDelta(s.puts.delta) : ""}</td>
      <td className={`cell-right${putITM ? " itm" : ""}`}>{pHasData ? fmtIV(s.puts.impl_vol) : ""}</td>
      <td className={`cell-right${putITM ? " itm" : ""}`}>{pHasData ? fmtPrice(s.puts.settlement) : ""}</td>
      <td className={`cell-right${putITM ? " itm" : ""} ${isPos(s.puts.oi_net_chg) ? "positive" : ""}`}>
        {s.puts.oi ? s.puts.oi_net_chg : ""}
      </td>
      <td className={`cell-right${putITM ? " itm" : ""}`}>{fmtNZ(s.puts.oi)}</td>
      <td className={`cell-right${putITM ? " itm" : ""}`}>{fmtN(s.puts.volume)}</td>
      <td className={`cell-right${putITM ? " itm" : ""}`}>{s.puts.trades > 0 ? s.puts.trades : ""}</td>
    </>
  );
}

export default function OptionsTable({ data, tradeDate }) {
  // Auto-expand first expiry of every product on load
  const initExpanded = useMemo(() => {
    const s = {};
    (data?.products || []).forEach((p) => {
      if (p.expiries?.length) s[p.expiries[0].name] = true;
    });
    return s;
  }, [data]);

  const [expandedExpiries, setExpandedExpiries] = useState(initExpanded);
  const [showAllStrikes,   setShowAllStrikes]   = useState({});

  if (!data?.products) return null;

  const toggleExpiry  = (n) => setExpandedExpiries((p) => ({ ...p, [n]: !p[n] }));
  const toggleShowAll = (n) => setShowAllStrikes((p) => ({ ...p, [n]: !p[n] }));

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
        {/* colgroup locks outer column widths */}
        <colgroup>
          {COL_W.map((w, i) => <col key={i} style={{ width: `${w}px` }} />)}
        </colgroup>

        <thead>
          <tr className="options-thead-row1">
            <th colSpan={7} className="opt-side-header calls-header">CALLS</th>
            <th className="opt-strike-header">STRIKE</th>
            <th colSpan={7} className="opt-side-header puts-header">PUTS</th>
          </tr>
          <tr className="options-thead-row2">
            {["# Tr.","Volume","OI","Net Chg","Settle","IV %","Delta",
              "Price",
              "Delta","IV %","Settle","Net Chg","OI","Volume","# Tr."]
              .map((h, i) => <th key={i} className="opt-col-header">{h}</th>)}
          </tr>
        </thead>

        <tbody>
          {data.products.map((product) => (
            <React.Fragment key={product.tenor}>

              {/* ── Orange underlying row ── */}
              <tr className="underlying-row" data-testid={`underlying-${product.tenor}`}>
                <td colSpan={15} className="underlying-cell">
                  <span className="und-label">
                    {product.tenor} Eris SOFR Futures &mdash; {product.product_code}
                  </span>
                  <span className="und-sep">|</span>
                  <span className="und-item">Underlying:&nbsp;<strong>{product.underlying_code}</strong></span>
                  <span className="und-sep">|</span>
                  <span className="und-item">Settlement:&nbsp;<strong>{Number(product.underlying_settlement).toFixed(4)}</strong></span>
                  {product.underlying_volume != null && (
                    <><span className="und-sep">|</span>
                    <span className="und-item">Volume:&nbsp;<strong>{Number(product.underlying_volume).toLocaleString()}</strong></span></>
                  )}
                  {product.underlying_oi != null && (
                    <><span className="und-sep">|</span>
                    <span className="und-item">OI:&nbsp;<strong>{Number(product.underlying_oi).toLocaleString()}</strong></span></>
                  )}
                </td>
              </tr>

              {/* ── Expiry rows ── */}
              {product.expiries.map((expiry) => {
                const isExp  = !!expandedExpiries[expiry.name];
                const showAll = !!showAllStrikes[expiry.name];
                const defaultStrikes = expiry.strikes.filter((s) => s.is_default_visible);

                return (
                  <React.Fragment key={expiry.name}>

                    {/* Blue combined-totals expiry row */}
                    <tr
                      className="expiry-row"
                      data-testid={`expiry-row-${expiry.name}`}
                      onClick={() => toggleExpiry(expiry.name)}
                      style={{ cursor: "pointer" }}
                    >
                      <td colSpan={15} className="expiry-full-cell">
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
                          <span className="expiry-metric"># Trades:&nbsp;<strong>{Number(expiry.total_trades).toLocaleString()}</strong></span>
                          <span className="expiry-metric">Volume:&nbsp;<strong>{Number(expiry.total_volume).toLocaleString()}</strong></span>
                          <span className="expiry-metric">OI:&nbsp;<strong>{Number(expiry.total_oi).toLocaleString()}</strong></span>
                          <span className={`expiry-metric ${isPos(expiry.total_oi_net_chg) ? "positive" : ""}`}>
                            Net Chg:&nbsp;<strong>{expiry.total_oi_net_chg}</strong>
                          </span>
                        </span>
                      </td>
                    </tr>

                    {isExp && (
                      <>
                        {/* ── MODE A: flat 5 default strikes (no scroller) ── */}
                        {!showAll && defaultStrikes.map((s) => (
                          <tr
                            key={s.strike}
                            className={`strike-row${s.is_atm ? " atm-row" : ""}`}
                            data-testid={`strike-row-${s.strike}`}
                          >
                            <StrikeCells s={s} />
                          </tr>
                        ))}

                        {/* ── MODE B: vertical scroller with ALL strikes ──
                            Uses an inner table with the SAME colgroup widths as the
                            outer thead, so columns are pixel-perfect aligned.          */}
                        {showAll && (
                          <tr className="scroll-container-row" data-testid={`scroll-row-${expiry.name}`}>
                            <td colSpan={15} style={{ padding: 0 }}>
                              <div
                                className="strike-scroller"
                                data-testid={`strike-scroller-${expiry.name}`}
                              >
                                <table
                                  className="strike-inner-table"
                                  style={{ tableLayout: "fixed", width: "100%", borderCollapse: "collapse" }}
                                >
                                  {/* Same colgroup = same proportional widths as outer table */}
                                  <colgroup>
                                    {COL_W.map((w, i) => <col key={i} style={{ width: `${w}px` }} />)}
                                  </colgroup>
                                  <tbody>
                                    {expiry.strikes.map((s) => (
                                      <tr
                                        key={s.strike}
                                        className={`strike-row${s.is_atm ? " atm-row" : ""}`}
                                        data-testid={`scroll-strike-${s.strike}`}
                                      >
                                        <StrikeCells s={s} />
                                      </tr>
                                    ))}
                                  </tbody>
                                </table>
                              </div>
                            </td>
                          </tr>
                        )}

                        {/* ── Toggle button row ── */}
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
              <span className="total-label">Total (All Options)</span>
              <span className="total-metric"># Trades:&nbsp;<strong>{Number(grand.trades).toLocaleString()}</strong></span>
              <span className="total-metric">Volume:&nbsp;<strong>{Number(grand.volume).toLocaleString()}</strong></span>
              <span className="total-metric">OI:&nbsp;<strong>{Number(grand.oi).toLocaleString()}</strong></span>
            </td>
          </tr>
        </tbody>
      </table>

      <div className="data-source-note" data-testid="options-source-note">
        Options data is simulated. Shaded cells = In-The-Money.
        Click <strong>+</strong> on any expiry to expand. Click <strong>▼ Show All Strikes</strong> to activate the vertical scroller.
      </div>
    </div>
  );
}
