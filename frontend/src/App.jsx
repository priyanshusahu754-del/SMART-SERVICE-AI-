import React, { useEffect, useState } from "react";
import DashboardLayout from "./layouts/DashboardLayout";
import OverviewPage from "./pages/OverviewPage";
import QueryAnalyzerPage from "./pages/QueryAnalyzerPage";
import QueryHistoryPage from "./pages/QueryHistoryPage";
import EscalationCenterPage from "./pages/EscalationCenterPage";
import AutomationInsightsPage from "./pages/AutomationInsightsPage";
import ReportsAnalyticsPage from "./pages/ReportsAnalyticsPage";
import SettingsPage from "./pages/SettingsPage";
import { api } from "./services/api";

export default function App() {
  const [activePage, setActivePage] = useState("overview");
  const [globalSearch, setGlobalSearch] = useState("");
  const [urgentEscalations, setUrgentEscalations] = useState([]);
  const [userProfile, setUserProfile] = useState(null);

  const refreshHeaderData = () => {
    api
      .getEscalations()
      .then((list) => {
        const urgent = list.filter(
          (c) =>
            (c.priority === "Critical" || c.priority === "High") &&
            c.status !== "Resolved" &&
            c.status !== "Closed"
        );
        setUrgentEscalations(urgent);
      })
      .catch(() => {});

    api
      .getSettings()
      .then(setUserProfile)
      .catch(() => {});
  };

  useEffect(() => {
    refreshHeaderData();
  }, []);

  return (
    <DashboardLayout
      activePage={activePage}
      onNavigate={setActivePage}
      globalSearch={globalSearch}
      onGlobalSearchChange={setGlobalSearch}
      urgentEscalations={urgentEscalations}
      userProfile={userProfile}
    >
      {activePage === "overview" && (
        <OverviewPage
          onOpenAnalyzer={() => setActivePage("analyzer")}
          onOpenEscalations={() => setActivePage("escalations")}
        />
      )}
      {activePage === "analyzer" && (
        <QueryAnalyzerPage onAnalysisCreated={refreshHeaderData} />
      )}
      {activePage === "history" && (
        <QueryHistoryPage
          initialSearch={globalSearch}
          onDataChanged={refreshHeaderData}
        />
      )}
      {activePage === "escalations" && (
        <EscalationCenterPage onEscalationUpdated={refreshHeaderData} />
      )}
      {activePage === "insights" && <AutomationInsightsPage />}
      {activePage === "reports" && <ReportsAnalyticsPage />}
      {activePage === "settings" && (
        <SettingsPage onSettingsUpdated={setUserProfile} />
      )}
    </DashboardLayout>
  );
}
