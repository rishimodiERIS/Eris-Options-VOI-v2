import "@/App.css";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import VolumeOIPage from "@/components/VolumeOIPage";

function App() {
  return (
    <div className="App">
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<VolumeOIPage />} />
          <Route path="/volumeopeninterest" element={<VolumeOIPage />} />
        </Routes>
      </BrowserRouter>
    </div>
  );
}

export default App;
