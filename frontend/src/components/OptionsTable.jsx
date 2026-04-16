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
function formatDisplayDate(isoDate) {
  if (!isoDate) return "";
  const [y, m, d] = isoDate.split("-");
  return `${m}/${d}/${y}`;
}

// shared col widths for header <th> and body <td> — ensures pixel-perfect alignment
const COL_W = [50, 68, 74, 68, 68, 58, 54, 78, 54, 58, 68, 68, 74, 68, 50];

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
  const [showAllStrikes, setShowAllStrikes] = useState({});

  if (!data?.products) return null;

  const toggleExpiry = (name) =>
    setExpandedExpiries((p) => ({ ...p, [name]: !p[name] }));

  const toggleShowAll = (name) =>
    setShowAllStrikes((p) => ({ ...p, [name]: !p[name] }));

  const getStrikes = (expiry, showAll) =>
    showAll ? expiry.strikes : expiry.strikes.filter((s) => s.is_default_visible);

  // Grand totals
  const grand = (data.products || []).reduce(
    (acc, p) =>
      (p.expiries || []).reduce(
        (a, e) => ({
          trades: a.trades + e.total_trades,
          volume: a.volume + e.total_volume,
          oi: a.oi + e.total_oi,
        }),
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
        {/* colgroup locks every column width so header + body always align */}
        <colgroup>
          {COL_W.map((w, i) => (
            <col key={i} style={{ width: `${w}px` }} />
          ))}
        </colgroup>

        <thead>
          {/* Row 1: CALLS | STRIKE | PUTS */}
          <tr className="options-thead-row1">
            <th colSpan={7} className="opt-side-header calls-header">
              CALLS
            </th>
            <th className="opt-strike-header">STRIKE</th>
            <th colSpan={7} className="opt-side-header puts-header">
              PUTS
            </th>
          </tr>
          {/* Row 2: individual column names */}
          <tr className="options-thead-row2">
            {[
              "# Tr.", "Volume", "OI", "Net Chg", "Settle", "IV %", "Delta",
              "Price",
              "Delta", "IV %", "Settle", "Net Chg", "OI", "Volume", "# Tr.",
            ].map((h, i) => (
              <th key={i} className="opt-col-header">
                {h}
              </th>
            ))}
          </tr>
        </thead>

        <tbody>
          {data.products.map((product) => (
            <React.Fragment key={product.tenor}>
              {/* ── Orange underlying row ── */}
              <tr className="underlying-row" data-testid={`underlying-${product.tenor}`}>
                <td colSpan={15} className="underlying-cell">
                  <span className="und-label">
                    {product.tenor} Eris SOFR Futures&nbsp;&mdash;&nbsp;{product.product_code}
                  </span>
                  <span className="und-sep">|</span>
                  <span className="und-item">
                    Underlying:&nbsp;<strong>{product.underlying_code}</strong>
                  </span>
                  <span className="und-sep">|</span>
                  <span className="und-item">
                    Settlement:&nbsp;<strong>{Number(product.underlying_settlement).toFixed(4)}</strong>
                  </span>
                  {product.underlying_volume != null && (
                    <>
                      <span className="und-sep">|</span>
                      <span className="und-item">
                        Volume:&nbsp;<strong>{Number(product.underlying_volume).toLocaleString()}</strong>
                      </span>
                    </>
                  )}
                  {product.underlying_oi != null && (
                    <>
                      <span className="und-sep">|</span>
                      <span className="und-item">
                        OI:&nbsp;<strong>{Number(product.underlying_oi).toLocaleString()}</strong>
                      </span>
                    </>
                  )}
                </td>
              </tr>

              {/* ── Expiry rows ── */}
              {product.expiries.map((expiry) => {
                const isExp = !!expandedExpiries[expiry.name];
                const showAll = !!showAllStrikes[expiry.name];
                const visStrikes = getStrikes(expiry, showAll);
                const totTrades = expiry.total_trades;
                const totVol = expiry.total_volume;
                const totOI = expiry.total_oi;
                const totNet = expiry.total_oi_net_chg;

                return (
                  <React.Fragment key={expiry.name}>
                    {/* Blue expiry / subtotal row — combined calls + puts */}
                    <tr
                      className="expiry-row"
                      data-testid={`expiry-row-${expiry.name}`}
                      onClick={() => toggleExpiry(expiry.name)}
                      style={{ cursor: "pointer" }}
                    >
                      <td
                        colSpan={15}
                        className="expiry-full-cell"
                        data-testid={`expiry-cell-${expiry.name}`}
                      >
                        <button
                          className="expiry-toggle"
                          data-testid={`expiry-toggle-${expiry.name}`}
                          onClick={(e) => {
                            e.stopPropagation();
                            toggleExpiry(expiry.name);
                          }}
                          aria-expanded={isExp}
                        >
                          {isExp ? "−" : "+"}
                        </button>
                        <span className="expiry-name">{expiry.name}</span>
                        <span className="expiry-totals">
                          <span className="expiry-metric">
                            # Trades:&nbsp;<strong>{Number(totTrades).toLocaleString()}</strong>
                          </span>
                          <span className="expiry-metric">
                            Volume:&nbsp;<strong>{Number(totVol).toLocaleString()}</strong>
                          </span>
                          <span className="expiry-metric">
                            OI:&nbsp;<strong>{Number(totOI).toLocaleString()}</strong>
                          </span>
                          <span className={`expiry-metric ${isPos(totNet) ? "positive" : ""}`}>
                            Net Chg:&nbsp;<strong>{totNet}</strong>
                          </span>
                        </span>
                      </td>
                    </tr>

                    {/* Strike rows */}
                    {isExp &&
                      visStrikes.map((s) => {
                        const callITM = s.atm_index < 0; // K < ATM → ITM for calls
                        const putITM = s.atm_index > 0;  // K > ATM → ITM for puts
                        const rowCls = s.is_atm
                          ? "strike-row atm-row"
                          : "strike-row";

                        // helper to check if a side has any data
                        const cHasData = s.calls.oi > 0 || s.calls.volume > 0;
                        const pHasData = s.puts.oi > 0 || s.puts.volume > 0;

                        return (
                          <tr
                            key={s.strike}
                            className={rowCls}
                            data-testid={`strike-row-${s.strike}`}
                          >
                            {/* ── CALLS side (7 cols) ── */}
                            <td className={`cell-right${callITM ? " itm" : ""}`}>
                              {s.calls.trades > 0 ? s.calls.trades : ""}
                            </td>
                            <td className={`cell-right${callITM ? " itm" : ""}`}>
                              {fmtN(s.calls.volume)}
                            </td>
                            <td className={`cell-right${callITM ? " itm" : ""}`}>
                              {fmtNZ(s.calls.oi)}
                            </td>
                            <td
                              className={`cell-right${callITM ? " itm" : ""} ${
                                isPos(s.calls.oi_net_chg) ? "positive" : ""
                              }`}
                            >
                              {s.calls.oi ? s.calls.oi_net_chg : ""}
                            </td>
                            <td className={`cell-right${callITM ? " itm" : ""}`}>
                              {cHasData ? fmtPrice(s.calls.settlement) : ""}
                            </td>
                            <td className={`cell-right${callITM ? " itm" : ""}`}>
                              {cHasData ? fmtIV(s.calls.impl_vol) : ""}
                            </td>
                            <td className={`cell-right${callITM ? " itm" : ""}`}>
                              {cHasData ? fmtDelta(s.calls.delta) : ""}
                            </td>

                            {/* ── STRIKE ── */}
                            <td
                              className={`strike-cell${s.is_atm ? " atm-strike" : ""}`}
                              data-testid={`strike-price-${s.strike}`}
                            >
                              {Number(s.strike).toFixed(3)}
                            </td>

                            {/* ── PUTS side (7 cols, mirror) ── */}
                            <td className={`cell-right${putITM ? " itm" : ""}`}>
                              {pHasData ? fmtDelta(s.puts.delta) : ""}
                            </td>
                            <td className={`cell-right${putITM ? " itm" : ""}`}>
                              {pHasData ? fmtIV(s.puts.impl_vol) : ""}
                            </td>
                            <td className={`cell-right${putITM ? " itm" : ""}`}>
                              {pHasData ? fmtPrice(s.puts.settlement) : ""}
                            </td>
                            <td
                              className={`cell-right${putITM ? " itm" : ""} ${
                                isPos(s.puts.oi_net_chg) ? "positive" : ""
                              }`}
                            >
                              {s.puts.oi ? s.puts.oi_net_chg : ""}
                            </td>
                            <td className={`cell-right${putITM ? " itm" : ""}`}>
                              {fmtNZ(s.puts.oi)}
                            </td>
                            <td className={`cell-right${putITM ? " itm" : ""}`}>
                              {fmtN(s.puts.volume)}
                            </td>
                            <td className={`cell-right${putITM ? " itm" : ""}`}>
                              {s.puts.trades > 0 ? s.puts.trades : ""}
                            </td>
                          </tr>
                        );
                      })}

                    {/* Show All / Less button row */}
                    {isExp && (
                      <tr
                        className="show-all-row"
                        data-testid={`show-all-row-${expiry.name}`}
                      >
                        <td colSpan={15} className="show-all-cell">
                          <button
                            className="show-all-btn"
                            data-testid={`show-all-btn-${expiry.name}`}
                            onClick={() => toggleShowAll(expiry.name)}
                          >
                            {showAll
                              ? "▲ Show Less"
                              : `▼ Show All ${expiry.strikes.length} Strikes`}
                          </button>
                        </td>
                      </tr>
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
              <span className="total-metric">
                # Trades:&nbsp;<strong>{Number(grand.trades).toLocaleString()}</strong>
              </span>
              <span className="total-metric">
                Volume:&nbsp;<strong>{Number(grand.volume).toLocaleString()}</strong>
              </span>
              <span className="total-metric">
                OI:&nbsp;<strong>{Number(grand.oi).toLocaleString()}</strong>
              </span>
            </td>
          </tr>
        </tbody>
      </table>

      <div className="data-source-note" data-testid="options-source-note">
        Options data is simulated. Shaded strikes = In-The-Money.
        Click&nbsp;<strong>+</strong>&nbsp;on any expiry row to expand/collapse. 
        Click&nbsp;<strong>▼ Show All Strikes</strong>&nbsp;to activate the full strike scroller.
      </div>
    </div>
  );
}
