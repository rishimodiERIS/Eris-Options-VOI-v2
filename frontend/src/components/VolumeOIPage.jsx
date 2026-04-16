import React, { useState, useEffect, useCallback } from "react";
import FuturesTable from "@/components/FuturesTable";
import SpreadsTable from "@/components/SpreadsTable";
import OptionsTable from "@/components/OptionsTable";

const API = process.env.REACT_APP_BACKEND_URL + "/api";

const TABS = [
  { id: "futures",        label: "Futures" },
  { id: "future-spreads", label: "Future Spreads" },
  { id: "options",        label: "Options" },
];

function formatDateParam(d) {
  if (!d) return "";
  const [y, m, day] = d.split("-");
  return `${m}/${day}/${y}`;
}

export default function VolumeOIPage() {
  const params = new URLSearchParams(window.location.search);
  const initDate = params.get("tradeDate") || new Date().toISOString().slice(0, 10);

  const [activeTab,    setActiveTab]    = useState("futures");
  const [tradeDate,    setTradeDate]    = useState(initDate);
  const [futuresData,  setFuturesData]  = useState(null);
  const [spreadsData,  setSpreadsData]  = useState(null);
  const [optionsData,  setOptionsData]  = useState(null);
  const [loading,      setLoading]      = useState(false);
  const [error,        setError]        = useState(null);

  const load = useCallback(async (tab, date) => {
    setLoading(true);
    setError(null);
    try {
      const ep = tab === "futures" ? "futures"
               : tab === "future-spreads" ? "spreads"
               : "options";
      const res = await fetch(`${API}/voi/${ep}?tradeDate=${date}`);
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      if (tab === "futures")        setFuturesData(data);
      else if (tab === "future-spreads") setSpreadsData(data);
      else                           setOptionsData(data);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { load(activeTab, tradeDate); }, [activeTab, tradeDate, load]);

  const handleDateChange = (e) => {
    setTradeDate(e.target.value);
    const url = new URL(window.location.href);
    url.searchParams.set("tradeDate", e.target.value);
    window.history.replaceState({}, "", url.toString());
  };

  const handleTabChange = (tab) => {
    setActiveTab(tab);
    setError(null);
  };

  return (
    <div className="voi-page">
      <h1 className="voi-title" data-testid="page-title">
        Volume, Open Interest &amp; Settlement Prices
      </h1>

      <div className="voi-toolbar" data-testid="toolbar">
        <nav className="voi-tabs" data-testid="tab-nav" role="tablist">
          {TABS.map((t) => (
            <button
              key={t.id}
              role="tab"
              aria-selected={activeTab === t.id}
              data-testid={`tab-${t.id}`}
              className={`voi-tab${activeTab === t.id ? " voi-tab--active" : ""}`}
              onClick={() => handleTabChange(t.id)}
            >
              {t.label}
            </button>
          ))}
        </nav>

        <div className="voi-date-wrap" data-testid="date-picker-wrap">
          <span className="voi-date-label">For Trading Date</span>
          <input
            type="date"
            data-testid="trade-date-input"
            className="voi-date-input"
            value={tradeDate}
            onChange={handleDateChange}
          />
        </div>
      </div>

      <div className="voi-content" data-testid="tab-content">
        {loading && (
          <div className="voi-loading" data-testid="loading-indicator">
            Loading...
          </div>
        )}
        {error && (
          <div className="voi-error" data-testid="error-message">
            Error loading data: {error}
          </div>
        )}

        {!loading && !error && activeTab === "futures" && futuresData && (
          <FuturesTable data={futuresData} tradeDate={tradeDate} />
        )}
        {!loading && !error && activeTab === "future-spreads" && spreadsData && (
          <SpreadsTable data={spreadsData} tradeDate={tradeDate} />
        )}
        {!loading && !error && activeTab === "options" && optionsData && (
          <OptionsTable data={optionsData} tradeDate={tradeDate} />
        )}
      </div>
    </div>
  );
}
