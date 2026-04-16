import React, { useState } from "react";

function fmtNum(v) {
  if (v === null || v === undefined) return "";
  return Number(v).toLocaleString();
}
function fmtFloat(v, dp = 4) {
  if (v === null || v === undefined) return "";
  return Number(v).toFixed(dp);
}
function fmtRate(v) {
  if (v === null || v === undefined) return "";
  return Number(v).toFixed(3);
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

export default function FuturesTable({ data, tradeDate }) {
  const [expanded, setExpanded] = useState({});

  if (!data || !data.products) return null;

  const { products, subtotals } = data;
  const dispDate = formatDisplayDate(tradeDate);

  const toggleGroup = (code) => {
    setExpanded((prev) => ({ ...prev, [code]: !prev[code] }));
  };

  return (
    <div className="table-scroll-wrap" data-testid="futures-table-wrap">
      <table className="voi-table" data-testid="futures-table">
        <thead>
          <tr className="voi-thead-row1">
            <th rowSpan={2} className="col-product">Product</th>
            <th rowSpan={2} className="col-fixed-rate">Fixed<br/>Rate</th>
            <th rowSpan={2} className="col-code">Contract<br/>Code</th>
            <th rowSpan={2} className="col-trades">
              # of Trades:<br/>{dispDate}
            </th>
            <th rowSpan={2} className="col-volume">
              Volume:<br/>{dispDate}
            </th>
            <th colSpan={2} className="col-oi-group">
              Open Interest (Final):<br/>{dispDate}
            </th>
            <th colSpan={3} className="col-settle-group">
              Settlement Values: {dispDate}
            </th>
          </tr>
          <tr className="voi-thead-row2">
            <th className="col-oi">Open Interest</th>
            <th className="col-netchg">Net Chg</th>
            <th className="col-npv">NPV</th>
            <th className="col-parrate">Par Rate (%)</th>
            <th className="col-price">Price</th>
          </tr>
        </thead>
        <tbody>
          {products.map((group) => {
            const isExp = !!expanded[group.code];
            const visibleContracts = isExp ? group.contracts : group.contracts.slice(0, 2);

            return (
              <React.Fragment key={group.code}>
                {/* Group row */}
                <tr className="voi-group-row" data-testid={`group-${group.code}`}>
                  <td className="col-product group-name">
                    <button
                      className="group-toggle"
                      data-testid={`toggle-${group.code}`}
                      onClick={() => toggleGroup(group.code)}
                      aria-expanded={isExp}
                    >
                      {isExp ? "−" : "+"}
                    </button>
                    {group.name}
                  </td>
                  <td></td>
                  <td className="cell-center">{group.code}</td>
                  <td className="cell-right">{fmtNum(group.trades)}</td>
                  <td className="cell-right">{fmtNum(group.volume)}</td>
                  <td className="cell-right">{fmtNum(group.oi)}</td>
                  <td className={`cell-right ${isPositive(group.oi_net_chg) ? "positive" : ""}`}>
                    {group.oi_net_chg || ""}
                  </td>
                  <td></td>
                  <td></td>
                  <td></td>
                </tr>

                {/* Contract rows */}
                {visibleContracts.map((c, i) => (
                  <tr key={c.code || i} className="voi-contract-row" data-testid={`contract-${c.code || i}`}>
                    <td className="col-product contract-name">{c.name}</td>
                    <td className="cell-center">{c.fixed_rate}</td>
                    <td className="cell-center">{c.code}</td>
                    <td className="cell-right">{fmtNum(c.trades)}</td>
                    <td className="cell-right">{fmtNum(c.volume)}</td>
                    <td className="cell-right">{fmtNum(c.oi)}</td>
                    <td className={`cell-right ${isPositive(c.oi_net_chg) ? "positive" : ""}`}>
                      {c.oi_net_chg || ""}
                    </td>
                    <td className="cell-right">{fmtNum(c.npv)}</td>
                    <td className="cell-right">{fmtRate(c.par_rate)}</td>
                    <td className="cell-right">{fmtFloat(c.price)}</td>
                  </tr>
                ))}

                {/* More / less */}
                {group.contracts.length > 2 && (
                  <tr className="voi-more-row" data-testid={`more-${group.code}`}>
                    <td colSpan={10}>
                      <button
                        className="more-link"
                        onClick={() => toggleGroup(group.code)}
                        data-testid={`more-btn-${group.code}`}
                      >
                        {isExp ? "(less…)" : `(more… ${group.contracts.length - 2} additional)`}
                      </button>
                    </td>
                  </tr>
                )}
              </React.Fragment>
            );
          })}

          {/* Subtotal rows */}
          {subtotals && Object.values(subtotals).map((row) => (
            <tr key={row.label} className="voi-subtotal-row" data-testid={`subtotal-${row.label}`}>
              <td className="col-product subtotal-name" colSpan={3}>{row.label}</td>
              <td className="cell-right subtotal-val">{fmtNum(row.trades)}</td>
              <td className="cell-right subtotal-val">{fmtNum(row.volume)}</td>
              <td className="cell-right subtotal-val">{fmtNum(row.oi)}</td>
              <td className={`cell-right subtotal-val ${isPositive(row.oi_net_chg) ? "positive" : ""}`}>
                {row.oi_net_chg || ""}
              </td>
              <td></td>
              <td></td>
              <td></td>
            </tr>
          ))}
        </tbody>
      </table>

      {data.source === "mock" && (
        <div className="data-source-note" data-testid="data-source-note">
          Showing representative data (live feed unavailable for this date)
        </div>
      )}
    </div>
  );
}
