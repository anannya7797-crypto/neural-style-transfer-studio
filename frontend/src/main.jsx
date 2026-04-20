import React, { useEffect, useMemo, useState } from "react";
import { createRoot } from "react-dom/client";
import { Download, ImagePlus, Loader2, Sparkles } from "lucide-react";
import "./styles.css";

const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000/api";

function App() {
  const [styles, setStyles] = useState([]);
  const [file, setFile] = useState(null);
  const [originalUrl, setOriginalUrl] = useState("");
  const [resultUrl, setResultUrl] = useState("");
  const [styleId, setStyleId] = useState("mosaic");
  const [strength, setStrength] = useState(0.75);
  const [maxSize, setMaxSize] = useState(768);
  const [format, setFormat] = useState("webp");
  const [status, setStatus] = useState("idle");
  const [message, setMessage] = useState("");
  const [inferenceMs, setInferenceMs] = useState("");

  useEffect(() => {
    fetch(`${API_URL}/styles/`)
      .then((response) => response.json())
      .then((data) => {
        setStyles(data.styles || []);
        if (data.styles?.[0]) {
          setStyleId(data.styles[0].id);
        }
      })
      .catch(() => setMessage("Backend is not reachable yet."));
  }, []);

  useEffect(() => {
    if (!file) {
      setOriginalUrl("");
      return;
    }
    const url = URL.createObjectURL(file);
    setOriginalUrl(url);
    return () => URL.revokeObjectURL(url);
  }, [file]);

  const selectedStyle = useMemo(
    () => styles.find((style) => style.id === styleId),
    [styles, styleId],
  );

  async function runTransfer() {
    if (!file) {
      setMessage("Choose an image first.");
      return;
    }

    setStatus("running");
    setMessage("");
    setInferenceMs("");

    const body = new FormData();
    body.append("image", file);
    body.append("style_id", styleId);
    body.append("strength", String(strength));
    body.append("max_size", String(maxSize));
    body.append("format", format);

    try {
      const response = await fetch(`${API_URL}/transfer/`, {
        method: "POST",
        body,
      });

      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.error || "Transfer failed.");
      }

      const blob = await response.blob();
      if (resultUrl) {
        URL.revokeObjectURL(resultUrl);
      }
      setResultUrl(URL.createObjectURL(blob));
      setInferenceMs(response.headers.get("X-Inference-Ms") || "");
      setStatus("done");
    } catch (error) {
      setStatus("idle");
      setMessage(error.message);
    }
  }

  return (
    <main className="shell">
      <section className="workspace">
        <aside className="controls">
          <div className="brand">
            <Sparkles aria-hidden="true" />
            <div>
              <h1>Neural Style Transfer Studio</h1>
              <p>CPU-first PyTorch art inference</p>
            </div>
          </div>

          <label className="dropzone">
            <input
              accept="image/*"
              type="file"
              onChange={(event) => {
                setFile(event.target.files?.[0] || null);
                setResultUrl("");
              }}
            />
            <ImagePlus aria-hidden="true" />
            <span>{file ? file.name : "Choose image"}</span>
          </label>

          <div className="field">
            <span>Style</span>
            <div className="style-grid">
              {styles.map((style) => (
                <button
                  className={style.id === styleId ? "style active" : "style"}
                  key={style.id}
                  onClick={() => setStyleId(style.id)}
                  style={{ "--accent": style.accent }}
                  type="button"
                >
                  <b>{style.name}</b>
                  <small>{style.description}</small>
                </button>
              ))}
            </div>
          </div>

          <div className="field">
            <label htmlFor="strength">Strength {Math.round(strength * 100)}%</label>
            <input
              id="strength"
              max="1"
              min="0"
              step="0.05"
              type="range"
              value={strength}
              onChange={(event) => setStrength(Number(event.target.value))}
            />
          </div>

          <div className="row">
            <label className="field compact" htmlFor="max-size">
              <span>Max size</span>
              <select
                id="max-size"
                value={maxSize}
                onChange={(event) => setMaxSize(Number(event.target.value))}
              >
                <option value="512">512 px</option>
                <option value="768">768 px</option>
                <option value="1024">1024 px</option>
                <option value="1280">1280 px</option>
              </select>
            </label>

            <label className="field compact" htmlFor="format">
              <span>Format</span>
              <select
                id="format"
                value={format}
                onChange={(event) => setFormat(event.target.value)}
              >
                <option value="webp">WEBP</option>
                <option value="png">PNG</option>
                <option value="jpeg">JPEG</option>
              </select>
            </label>
          </div>

          <button className="primary" disabled={status === "running"} onClick={runTransfer} type="button">
            {status === "running" ? <Loader2 className="spin" aria-hidden="true" /> : <Sparkles aria-hidden="true" />}
            <span>{status === "running" ? "Rendering" : "Transfer Style"}</span>
          </button>

          {resultUrl && (
            <a className="download" download={`stylized-${selectedStyle?.id || "image"}.${format}`} href={resultUrl}>
              <Download aria-hidden="true" />
              Download result
            </a>
          )}

          {message && <p className="message">{message}</p>}
          {inferenceMs && <p className="metric">Inference: {inferenceMs} ms</p>}
        </aside>

        <section className="preview">
          <Panel title="Original" imageUrl={originalUrl} emptyText="Upload an image to begin." />
          <Panel title={selectedStyle ? selectedStyle.name : "Stylized"} imageUrl={resultUrl} emptyText="Run transfer to create the stylized preview." />
        </section>
      </section>
    </main>
  );
}

function Panel({ title, imageUrl, emptyText }) {
  return (
    <article className="panel">
      <div className="panel-top">
        <h2>{title}</h2>
      </div>
      <div className="image-stage">
        {imageUrl ? <img alt={title} src={imageUrl} /> : <span>{emptyText}</span>}
      </div>
    </article>
  );
}

createRoot(document.getElementById("root")).render(<App />);

