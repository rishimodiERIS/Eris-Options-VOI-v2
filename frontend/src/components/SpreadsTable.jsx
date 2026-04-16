import React, { useState } from "react";

function fmtNum(v) {
  if (v === null || v === undefined) return "";
  return Number(v).toLocaleString();
}
function fmtFloat(v, dp = 4) {
  if (v === null || v === undefined) return "";
  return Number(v).toFixed(dp);
}
function isPositive(chg) {
  if (!chg) return false;
  return String(chg).trim().startsWith("+");
}
function formatDisplayDate(isoDate) {
  if (!isoDate) return "";
  const [y, m, d] = isoDate.split("-");
  return `${m}/${d}/${y}`;
}

export default function SpreadsTable({ data, tradeDate }) {
  const [expanded, setExpanded] = useState({});

  if (!data || !data.products) return null;
  const { products, subtotals } = data;
  const dispDate = formatDisplayDate(tradeDate);

  const toggleGroup = (name) => {
    setExpanded((prev) => ({ ...prev, [name]: !prev[name] }));
  };

  return (
    <div className="table-scroll-wrap" data-testid="spreads-table-wrap">
      <table className="voi-table spreads-table" data-testid="spreads-table">
        <thead>
          <tr className="voi-thead-row1">
            <th className="col-spread-name">Spread</th>
            <th className="col-globex">Globex Code</th>
            <th className="col-bloomberg">Bloomberg</th>
            <th className="col-leg1">Ratio Leg 1</th>
            <th className="col-leg2">Ratio Leg 2</th>
            <th className="col-trades">
              # of Trades:<br />{dispDate}
            </th>
            <th className="col-volume">
              Volume:<br />{dispDate}
            </th>
            <th className="col-price">Leg 1 Price</th>
            <th className="col-price">Leg 2 Price</th>
            <th className="col-spread-bp">Spread (bp)</th>
          </tr>
        </thead>
        <tbody>
          {products.map((group) => {
            const key = group.name;
            const isExp = !!expanded[key];
            const visible = isExp ? group.contracts : group.contracts.slice(0, 2);

            return (
              <React.Fragment key={key}>
                {/* Group row */}
                <tr className="voi-group-row" data-testid={`spread-group-${key}`}>
                  <td className="col-product group-name" colSpan={1}>
                    <button
                      className="group-toggle"
                      data-testid={`spread-toggle-${key}`}
                      onClick={() => toggleGroup(key)}
                      aria-expanded={isExp}
                    >
                      {isExp ? "−" : "+"}
                    </button>
                    {group.name}
                  </td>
                  <td></td>
                  <td></td>
                  <td></td>
                  <td></td>
                  <td className="cell-right">{fmtNum(group.trades)}</td>
                  <td className="cell-right">{fmtNum(group.volume)}</td>
                  <td></td>
                  <td></td>
                  <td></td>
                </tr>

                {/* Contract rows */}
                {visible.map((c, i) => (
                  <tr key={i} className="voi-contract-row" data-testid={`spread-contract-${i}`}>
                    <td className="col-product contract-name">{c.name}</td>
                    <td className="cell-center">{c.globex_code}</td>
                    <td className="cell-center">{c.bloomberg}</td>
                    <td className="cell-center">{c.ratio_leg1}</td>
                    <td className="cell-center">{c.ratio_leg2}</td>
                    <td className="cell-right">{fmtNum(c.trades)}</td>
                    <td className="cell-right">{fmtNum(c.volume)}</td>
                    <td className="cell-right">{fmtFloat(c.leg1_price)}</td>
                    <td className="cell-right">{fmtFloat(c.leg2_price)}</td>
                    <td className={`cell-right ${isPositive(c.spread_bp) ? "positive" : ""}`}>
                      {c.spread_bp !== null && c.spread_bp !== undefined ? Number(c.spread_bp).toFixed(1) : ""}
                    </td>
                  </tr>
                ))}

                {group.contracts.length > 2 && (
                  <tr className="voi-more-row" data-testid={`spread-more-${key}`}>
                    <td colSpan={10}>
                      <button
                        className="more-link"
                        onClick={() => toggleGroup(key)}
                        data-testid={`spread-more-btn-${key}`}
                      >
                        {isExp ? "(less…)" : "(more…)"}
                      </button>
                    </td>
                  </tr>
                )}
              </React.Fragment>
            );
          })}

          {/* Subtotals */}
          {subtotals && Object.values(subtotals).map((row) => (
            <tr key={row.label} className="voi-subtotal-row" data-testid={`spread-subtotal-${row.label}`}>
              <td className="col-product subtotal-name" colSpan={5}>{row.label}</td>
              <td className="cell-right subtotal-val">{fmtNum(row.trades)}</td>
              <td className="cell-right subtotal-val">{fmtNum(row.volume)}</td>
              <td></td><td></td><td></td>
            </tr>
          ))}
        </tbody>
      </table>

      {data.source === "mock" && (
        <div className="data-source-note" data-testid="spreads-source-note">
          Showing representative data (live feed unavailable for this date)
        </div>
      )}
    </div>
  );
}
