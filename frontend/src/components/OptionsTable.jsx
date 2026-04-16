import React, { useState, useRef, useEffect } from "react";

function fmtN(v) {
  if (v === null || v === undefined || v === 0) return "";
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
function fmtNum(v) {
  if (v === null || v === undefined) return "";
  return Number(v).toLocaleString();
}
function isPos(chg) {
  return chg && String(chg).trim().startsWith("+");
}
function formatDisplayDate(isoDate) {
  if (!isoDate) return "";
  const [y, m, d] = isoDate.split("-");
  return `${m}/${d}/${y}`;
}

// Single row of strikes for one expiry
function StrikeRows({ strikes, atm_strike }) {
  const containerRef = useRef(null);

  useEffect(() => {
    if (!containerRef.current) return;
    const rows = containerRef.current.querySelectorAll("tr.strike-row");
    const atmIdx = Array.from(rows).findIndex((r) => r.classList.contains("atm-row"));
    if (atmIdx >= 0) {
      // Scroll so ATM is centered: show ATM-2 to ATM+2
      const startIdx = Math.max(atmIdx - 2, 0);
      const rowHeight = rows[0] ? rows[0].getBoundingClientRect().height || 26 : 26;
      containerRef.current.scrollTop = startIdx * rowHeight;
    }
  }, []);

  return (
    <div
      ref={containerRef}
      className="strike-scroll-container"
      data-testid="strike-scroll-container"
    >
      <table className="strike-inner-table">
        <tbody>
          {strikes.map((s) => (
            <tr
              key={s.strike}
              className={`strike-row${s.is_atm ? " atm-row" : ""}`}
              data-testid={`strike-row-${s.strike}`}
            >
              {/* CALLS side */}
              <td className="cell-right">{s.calls.trades > 0 ? s.calls.trades : ""}</td>
              <td className="cell-right">{fmtN(s.calls.volume)}</td>
              <td className="cell-right">{fmtN(s.calls.oi)}</td>
              <td className={`cell-right ${isPos(s.calls.oi_net_chg) ? "positive" : ""}`}>
                {s.calls.oi !== 0 ? s.calls.oi_net_chg : ""}
              </td>
              <td className="cell-right">{s.calls.oi > 0 || s.calls.volume > 0 ? fmtPrice(s.calls.settlement) : ""}</td>
              <td className="cell-right">{s.calls.oi > 0 || s.calls.volume > 0 ? fmtIV(s.calls.impl_vol) : ""}</td>
              <td className="cell-right delta-cell">{s.calls.oi > 0 || s.calls.volume > 0 ? fmtDelta(s.calls.delta) : ""}</td>

              {/* STRIKE */}
              <td className={`strike-cell${s.is_atm ? " atm-strike" : ""}`} data-testid={`strike-price-${s.strike}`}>
                {Number(s.strike).toFixed(3)}
              </td>

              {/* PUTS side */}
              <td className="cell-right delta-cell">{s.puts.oi > 0 || s.puts.volume > 0 ? fmtDelta(s.puts.delta) : ""}</td>
              <td className="cell-right">{s.puts.oi > 0 || s.puts.volume > 0 ? fmtIV(s.puts.impl_vol) : ""}</td>
              <td className="cell-right">{s.puts.oi > 0 || s.puts.volume > 0 ? fmtPrice(s.puts.settlement) : ""}</td>
              <td className={`cell-right ${isPos(s.puts.oi_net_chg) ? "positive" : ""}`}>
                {s.puts.oi !== 0 ? s.puts.oi_net_chg : ""}
              </td>
              <td className="cell-right">{fmtN(s.puts.oi)}</td>
              <td className="cell-right">{fmtN(s.puts.volume)}</td>
              <td className="cell-right">{s.puts.trades > 0 ? s.puts.trades : ""}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

// Blue expiry subtotal row with expand/collapse
function ExpirySection({ expiry, isExpanded, onToggle, dispDate }) {
  return (
    <>
      {/* Blue subtotal/expiry row */}
      <tr
        className="expiry-row"
        data-testid={`expiry-row-${expiry.name}`}
        onClick={onToggle}
        style={{ cursor: "pointer" }}
      >
        <td colSpan={7} className="expiry-calls-side">
          <span className="expiry-totals">
            <span className="expiry-metric"># Tr: <strong>{fmtNum(expiry.call_total_trades)}</strong></span>
            <span className="expiry-metric">Vol: <strong>{fmtNum(expiry.call_total_volume)}</strong></span>
            <span className="expiry-metric">OI: <strong>{fmtNum(expiry.call_total_oi)}</strong></span>
          </span>
        </td>
        <td className="expiry-label-cell">
          <button
            className="expiry-toggle"
            data-testid={`expiry-toggle-${expiry.name}`}
            onClick={(e) => { e.stopPropagation(); onToggle(); }}
            aria-expanded={isExpanded}
          >
            {isExpanded ? "−" : "+"}
          </button>
          <span className="expiry-name">{expiry.name}</span>
          <span className="expiry-dte">{expiry.dte}d</span>
        </td>
        <td colSpan={7} className="expiry-puts-side">
          <span className="expiry-totals">
            <span className="expiry-metric">OI: <strong>{fmtNum(expiry.put_total_oi)}</strong></span>
            <span className="expiry-metric">Vol: <strong>{fmtNum(expiry.put_total_volume)}</strong></span>
            <span className="expiry-metric"># Tr: <strong>{fmtNum(expiry.put_total_trades)}</strong></span>
          </span>
        </td>
      </tr>

      {/* Strike headers + rows */}
      {isExpanded && (
        <tr className="strike-container-row" data-testid={`strikes-${expiry.name}`}>
          <td colSpan={15} style={{ padding: 0 }}>
            <StrikeRows strikes={expiry.strikes} atm_strike={expiry.atm_strike} />
          </td>
        </tr>
      )}
    </>
  );
}

export default function OptionsTable({ data, tradeDate }) {
  const [expandedExpiries, setExpandedExpiries] = useState({});

  if (!data || !data.products) return null;

  const dispDate = formatDisplayDate(tradeDate);

  const toggleExpiry = (name) => {
    setExpandedExpiries((prev) => ({ ...prev, [name]: !prev[name] }));
  };

  // Calculate grand totals across all products/expiries
  const grandTotal = data.products.reduce(
    (acc, p) =>
      p.expiries.reduce((a2, e) => ({
        trades:  a2.trades  + e.total_trades,
        volume:  a2.volume  + e.total_volume,
        oi:      a2.oi      + e.total_oi,
      }), acc),
    { trades: 0, volume: 0, oi: 0 }
  );

  return (
    <div className="options-wrap" data-testid="options-table-wrap">
      {/* Options main table */}
      <div className="options-table-container">
        <table className="options-table" data-testid="options-table">
          <thead>
            {/* Row 1: CALLS | STRIKE | PUTS headers */}
            <tr className="options-thead-row1">
              <th colSpan={7} className="opt-side-header calls-header">CALLS</th>
              <th className="opt-strike-header">STRIKE</th>
              <th colSpan={7} className="opt-side-header puts-header">PUTS</th>
            </tr>
            {/* Row 2: individual column names */}
            <tr className="options-thead-row2">
              {/* Calls */}
              <th className="opt-col-narrow"># Tr.</th>
              <th className="opt-col-medium">Volume</th>
              <th className="opt-col-medium">OI</th>
              <th className="opt-col-medium">Net Chg</th>
              <th className="opt-col-medium">Settle</th>
              <th className="opt-col-narrow">IV %</th>
              <th className="opt-col-narrow">Delta</th>
              {/* Center */}
              <th className="opt-strike-col">Price</th>
              {/* Puts (mirror) */}
              <th className="opt-col-narrow">Delta</th>
              <th className="opt-col-narrow">IV %</th>
              <th className="opt-col-medium">Settle</th>
              <th className="opt-col-medium">Net Chg</th>
              <th className="opt-col-medium">OI</th>
              <th className="opt-col-medium">Volume</th>
              <th className="opt-col-narrow"># Tr.</th>
            </tr>
          </thead>

          <tbody>
            {data.products.map((product) => (
              <React.Fragment key={product.tenor}>
                {/* Orange underlying row */}
                <tr
                  className="underlying-row"
                  data-testid={`underlying-${product.tenor}`}
                >
                  <td colSpan={15} className="underlying-cell">
                    <span className="underlying-text">
                      <span className="und-label">{product.label}</span>
                      <span className="und-divider">|</span>
                      <span className="und-code">Underlying: {product.underlying_code}</span>
                      <span className="und-divider">|</span>
                      <span className="und-field">
                        Settlement: <strong>{Number(product.underlying_settlement).toFixed(4)}</strong>
                      </span>
                      {product.underlying_volume != null && (
                        <>
                          <span className="und-divider">|</span>
                          <span className="und-field">
                            Volume: <strong>{fmtNum(product.underlying_volume)}</strong>
                          </span>
                        </>
                      )}
                      {product.underlying_oi != null && (
                        <>
                          <span className="und-divider">|</span>
                          <span className="und-field">
                            OI: <strong>{fmtNum(product.underlying_oi)}</strong>
                          </span>
                        </>
                      )}
                    </span>
                  </td>
                </tr>

                {/* Expiry rows */}
                {product.expiries.map((expiry) => (
                  <ExpirySection
                    key={expiry.name}
                    expiry={expiry}
                    isExpanded={!!expandedExpiries[expiry.name]}
                    onToggle={() => toggleExpiry(expiry.name)}
                    dispDate={dispDate}
                  />
                ))}
              </React.Fragment>
            ))}

            {/* Grand totals row */}
            <tr className="options-total-row" data-testid="options-grand-total">
              <td colSpan={15} className="options-total-cell">
                <span className="total-label">Total (All Options)</span>
                <span className="total-metric">
                  Total Trades: <strong>{fmtNum(grandTotal.trades)}</strong>
                </span>
                <span className="total-metric">
                  Total Volume: <strong>{fmtNum(grandTotal.volume)}</strong>
                </span>
                <span className="total-metric">
                  Total OI: <strong>{fmtNum(grandTotal.oi)}</strong>
                </span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div className="data-source-note" data-testid="options-source-note">
        Options data is simulated based on live underlying settlement prices. 
        Click <strong>+</strong> on any expiry row to expand strikes (default 5 shown, scroll for more).
      </div>
    </div>
  );
}
