import React, { useState, useEffect, useRef, useCallback } from 'react';

const API_URL = 'http://localhost:5000/api';

// === CONSTANTES ===
const BIOME_COLORS = {
  plaine: '#7CB342',
  desert: '#E8B931',
  marais: '#2D5A3D'
};

const BIOME_NAMES = {
  plaine: 'Plaine',
  desert: 'Désert',
  marais: 'Marais'
};

const SAISONS = ['printemps', 'ete', 'automne', 'hiver'];
const SAISON_LABELS = {
  printemps: '🌸 Printemps',
  ete: '☀️ Été',
  automne: '🍂 Automne',
  hiver: '❄️ Hiver'
};

// === UTILITAIRES ===
const getPlantColor = (rSoleil) => {
  // rSoleil varie de 0 à 2
  // 0 = bleu (résistance pluie max), 2 = jaune (résistance soleil max)
  const t = rSoleil / 2;
  const r = Math.round(59 + t * (234 - 59));
  const g = Math.round(130 + t * (179 - 130));
  const b = Math.round(246 + t * (8 - 246));
  return `rgb(${r}, ${g}, ${b})`;
};

// === COMPOSANTS ===
const ParamSlider = ({ label, value, onChange, min, max, step, unit = '', tooltip = '' }) => (
  <div className="param-row" title={tooltip}>
    <label>{label}</label>
    <div className="slider-container">
      <input
        type="range"
        min={min}
        max={max}
        step={step}
        value={value}
        onChange={(e) => onChange(parseFloat(e.target.value))}
      />
      <span className="value">{typeof value === 'number' ? (step < 1 ? value.toFixed(2) : value) : value}{unit}</span>
    </div>
  </div>
);

const BiomeToggle = ({ biome, selected, onToggle }) => (
  <button
    className={`biome-toggle ${selected ? 'selected' : ''}`}
    style={{
      backgroundColor: selected ? BIOME_COLORS[biome] : '#1a1a2e',
      borderColor: BIOME_COLORS[biome]
    }}
    onClick={() => onToggle(biome)}
  >
    {BIOME_NAMES[biome]}
  </button>
);

const GrilleVisu = ({ state, cellSize }) => {
  if (!state || !state.grille_biomes) return null;

  const { grille_biomes, plantes, dimension } = state;
  const [width, height] = dimension;

  // Créer une map des plantes par position
  const plantesMap = {};
  plantes.forEach(p => {
    plantesMap[`${p.x}-${p.y}`] = p;
  });

  return (
    <div
      className="grille"
      style={{
        display: 'grid',
        gridTemplateColumns: `repeat(${width}, ${cellSize}px)`,
        gap: '1px',
        background: '#0a0a14'
      }}
    >
      {grille_biomes.map((row, y) =>
        row.map((biome, x) => {
          const plante = plantesMap[`${x}-${y}`];
          return (
            <div
              key={`${x}-${y}`}
              className="cell"
              style={{
                width: cellSize,
                height: cellSize,
                backgroundColor: BIOME_COLORS[biome] || '#555',
                position: 'relative'
              }}
            >
              {plante && (
                <div
                  className="plante"
                  style={{
                    position: 'absolute',
                    top: '50%',
                    left: '50%',
                    transform: 'translate(-50%, -50%)',
                    width: Math.max(3, cellSize * 0.6),
                    height: Math.max(3, cellSize * 0.6),
                    borderRadius: '50%',
                    backgroundColor: getPlantColor(plante.r_soleil),
                    boxShadow: `0 0 ${cellSize * 0.3}px ${getPlantColor(plante.r_soleil)}`,
                    opacity: 0.5 + (plante.energie / 400)
                  }}
                  title={`R☀️: ${plante.r_soleil.toFixed(2)} | E: ${plante.energie.toFixed(0)} | Age: ${plante.age}`}
                />
              )}
            </div>
          );
        })
      )}
    </div>
  );
};

const StatsPanel = ({ state }) => {
  if (!state) return null;

  const { temps, stats_biomes, meteo, nb_plantes_vivantes, nb_plantes_mortes } = state;

  return (
    <div className="stats-panel">
      <h3>📊 Statistiques</h3>

      <div className="stats-time">
        <span>Année {(temps?.annee || 0) + 1}</span>
        <span>{SAISON_LABELS[temps?.saison] || '🌸 Printemps'}</span>
        <span>Jour {(temps?.jour || 0) + 1}</span>
        <span>Tick {temps?.tick || 0}</span>
      </div>

      <div className="stats-global">
        <div className="stat-item">
          <span className="stat-label">🌱 Vivantes</span>
          <span className="stat-value">{nb_plantes_vivantes || 0}</span>
        </div>
        <div className="stat-item">
          <span className="stat-label">💀 Mortes</span>
          <span className="stat-value">{nb_plantes_mortes || 0}</span>
        </div>
      </div>

      <div className="stats-biomes">
        {stats_biomes && Object.entries(stats_biomes).map(([biome, stats]) => (
          <div key={biome} className="biome-stats" style={{ borderColor: BIOME_COLORS[biome] }}>
            <h4 style={{ color: BIOME_COLORS[biome] }}>{BIOME_NAMES[biome]}</h4>
            <div className="biome-stat-row">
              <span>Population:</span>
              <span>{stats.nb_plantes}</span>
            </div>
            <div className="biome-stat-row">
              <span>R. Soleil moy:</span>
              <span>{stats.r_soleil_moy.toFixed(2)}</span>
            </div>
            <div className="biome-stat-row">
              <span>R. Pluie moy:</span>
              <span>{stats.r_pluie_moy.toFixed(2)}</span>
            </div>
            <div className="biome-stat-row">
              <span>Énergie moy:</span>
              <span>{stats.energie_moy.toFixed(1)}</span>
            </div>
            {meteo && meteo[biome] && (
              <div className="meteo-display">
                <span style={{ color: '#fbbf24' }}>☀️ {(meteo[biome].soleil * 100).toFixed(0)}%</span>
                <span style={{ color: '#94a3b8' }}>☁️ {(meteo[biome].nuage * 100).toFixed(0)}%</span>
                <span style={{ color: '#60a5fa' }}>🌧️ {(meteo[biome].pluie * 100).toFixed(0)}%</span>
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
};

// === COMPOSANT PRINCIPAL ===
export default function PlantSimulatorFrontend() {
  // Configuration
  const [config, setConfig] = useState({
    dimension: [30, 30],
    biomes: ['plaine', 'desert'],
    strategie: 'bandes_verticales',
    saison_depart: 'printemps',
    avec_saison: true,
    params_plantes: {
      nb_plantes_init: 10,
      r_soleil_init: 1.0,
      r_pluie_init: 1.0,
      gain_max: 1.0,
      alpha: 1.125,
      k_graine: 5,
      k_vent: 3,
      proba_mutation: 0.1,
      sigma_mutation: 0.15,
      energie_max: 200,
      contrainte_biologique: 0.1,
      age_max: 240
    }
  });

  // État de la simulation
  const [state, setState] = useState(null);
  const [isRunning, setIsRunning] = useState(false);
  const [speed, setSpeed] = useState(50);
  const [ticksPerStep, setTicksPerStep] = useState(1);
  const [showConfig, setShowConfig] = useState(true);
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);

  const intervalRef = useRef(null);

  // === API CALLS ===
  const initSimulation = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await fetch(`${API_URL}/init`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(config)
      });
      const data = await response.json();
      if (data.status === 'ok') {
        setState(data.state);
        setShowConfig(false);
      } else {
        setError(data.message);
      }
    } catch (err) {
      setError(`Erreur de connexion: ${err.message}. Assurez-vous que l'API est lancée (python api.py)`);
    }
    setLoading(false);
  };

  const doTick = useCallback(async () => {
    try {
      const response = await fetch(`${API_URL}/tick`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ nb_ticks: ticksPerStep })
      });
      const data = await response.json();
      if (data.status === 'ok') {
        setState(data.state);
      }
    } catch (err) {
      setIsRunning(false);
      setError(`Erreur: ${err.message}`);
    }
  }, [ticksPerStep]);

  const resetSimulation = async () => {
    setIsRunning(false);
    try {
      await fetch(`${API_URL}/reset`, { method: 'POST' });
    } catch (err) {
      // Ignore
    }
    setState(null);
    setShowConfig(true);
  };

  // === BOUCLE DE SIMULATION ===
  useEffect(() => {
    if (isRunning) {
      intervalRef.current = setInterval(doTick, Math.max(20, 300 - speed * 3));
    } else {
      clearInterval(intervalRef.current);
    }
    return () => clearInterval(intervalRef.current);
  }, [isRunning, speed, doTick]);

  // === HANDLERS ===
  const updateConfig = (path, value) => {
    setConfig(prev => {
      const newConfig = { ...prev };
      if (path.includes('.')) {
        const [parent, child] = path.split('.');
        newConfig[parent] = { ...newConfig[parent], [child]: value };
      } else {
        newConfig[path] = value;
      }
      return newConfig;
    });
  };

  const toggleBiome = (biome) => {
    setConfig(prev => {
      const biomes = prev.biomes.includes(biome)
        ? prev.biomes.filter(b => b !== biome)
        : [...prev.biomes, biome];
      return { ...prev, biomes: biomes.length > 0 ? biomes : prev.biomes };
    });
  };

  // Calcul taille cellule
  const cellSize = state
    ? Math.max(6, Math.min(18, Math.floor(550 / Math.max(state.dimension[0], state.dimension[1]))))
    : 12;

  return (
    <div className="simulator-container">
      <style>{`
        @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700&family=Rajdhani:wght@400;500;600&display=swap');

        .simulator-container {
          min-height: 100vh;
          background: linear-gradient(135deg, #0a0a14 0%, #1a1a2e 50%, #16213e 100%);
          color: #e0e0e0;
          font-family: 'Rajdhani', sans-serif;
          padding: 20px;
        }

        h1 {
          font-family: 'Orbitron', sans-serif;
          text-align: center;
          font-size: 1.8rem;
          background: linear-gradient(90deg, #7CB342, #E8B931, #3b82f6);
          -webkit-background-clip: text;
          -webkit-text-fill-color: transparent;
          margin-bottom: 20px;
          text-transform: uppercase;
          letter-spacing: 2px;
        }

        .error-banner {
          background: #dc2626;
          color: white;
          padding: 12px 20px;
          border-radius: 8px;
          margin-bottom: 20px;
          text-align: center;
        }

        .main-layout {
          display: flex;
          gap: 20px;
          max-width: 1400px;
          margin: 0 auto;
        }

        .config-panel, .stats-panel {
          background: rgba(26, 26, 46, 0.95);
          border: 1px solid #3b82f6;
          border-radius: 12px;
          padding: 20px;
          box-shadow: 0 0 30px rgba(59, 130, 246, 0.15);
        }

        .config-panel {
          flex: 0 0 340px;
          max-height: 85vh;
          overflow-y: auto;
        }

        .config-panel h2, .stats-panel h3 {
          font-family: 'Orbitron', sans-serif;
          color: #7CB342;
          margin-bottom: 15px;
          font-size: 1rem;
          border-bottom: 1px solid #3b82f6;
          padding-bottom: 10px;
        }

        .config-section {
          margin-bottom: 20px;
        }

        .config-section h3 {
          color: #E8B931;
          font-size: 0.9rem;
          margin-bottom: 10px;
        }

        .param-row {
          margin-bottom: 10px;
        }

        .param-row label {
          display: block;
          font-size: 0.82rem;
          color: #aaa;
          margin-bottom: 3px;
        }

        .slider-container {
          display: flex;
          align-items: center;
          gap: 10px;
        }

        .slider-container input[type="range"] {
          flex: 1;
          height: 5px;
          background: #1a1a2e;
          border-radius: 3px;
          appearance: none;
        }

        .slider-container input[type="range"]::-webkit-slider-thumb {
          appearance: none;
          width: 14px;
          height: 14px;
          background: #7CB342;
          border-radius: 50%;
          cursor: pointer;
          box-shadow: 0 0 8px #7CB342;
        }

        .slider-container .value {
          min-width: 45px;
          text-align: right;
          font-family: 'Orbitron', sans-serif;
          font-size: 0.8rem;
          color: #7CB342;
        }

        .biome-toggles, .saison-select {
          display: flex;
          gap: 8px;
          flex-wrap: wrap;
        }

        .biome-toggle {
          padding: 8px 14px;
          border: 2px solid;
          border-radius: 8px;
          cursor: pointer;
          font-family: 'Rajdhani', sans-serif;
          font-weight: 600;
          transition: all 0.2s ease;
          color: white;
          font-size: 0.9rem;
        }

        .biome-toggle.selected {
          box-shadow: 0 0 12px currentColor;
        }

        .saison-btn {
          padding: 6px 12px;
          background: #1a1a2e;
          border: 1px solid #3b82f6;
          border-radius: 6px;
          color: #e0e0e0;
          cursor: pointer;
          transition: all 0.2s ease;
          font-size: 0.85rem;
        }

        .saison-btn.selected {
          background: #3b82f6;
          box-shadow: 0 0 8px #3b82f6;
        }

        .start-btn {
          width: 100%;
          padding: 14px;
          background: linear-gradient(135deg, #7CB342, #4a7c23);
          border: none;
          border-radius: 8px;
          color: white;
          font-family: 'Orbitron', sans-serif;
          font-size: 1rem;
          cursor: pointer;
          text-transform: uppercase;
          letter-spacing: 2px;
          transition: all 0.2s ease;
          margin-top: 15px;
        }

        .start-btn:hover:not(:disabled) {
          transform: scale(1.02);
          box-shadow: 0 0 20px #7CB342;
        }

        .start-btn:disabled {
          opacity: 0.6;
          cursor: not-allowed;
        }

        .simulation-area {
          flex: 1;
          display: flex;
          flex-direction: column;
          gap: 12px;
        }

        .controls {
          display: flex;
          gap: 10px;
          align-items: center;
          flex-wrap: wrap;
          background: rgba(26, 26, 46, 0.95);
          padding: 12px 15px;
          border-radius: 10px;
          border: 1px solid #3b82f6;
        }

        .control-btn {
          padding: 8px 18px;
          border: none;
          border-radius: 6px;
          cursor: pointer;
          font-family: 'Rajdhani', sans-serif;
          font-weight: 600;
          font-size: 0.95rem;
          transition: all 0.2s ease;
        }

        .play-btn { background: #22c55e; color: white; }
        .play-btn.paused { background: #ef4444; }
        .step-btn { background: #3b82f6; color: white; }
        .reset-btn { background: #6b7280; color: white; }

        .control-btn:hover { transform: scale(1.05); }
        .control-btn:disabled { opacity: 0.5; cursor: not-allowed; transform: none; }

        .speed-control {
          display: flex;
          align-items: center;
          gap: 8px;
          margin-left: auto;
        }

        .speed-control label {
          color: #aaa;
          font-size: 0.85rem;
        }

        .speed-control input {
          width: 80px;
        }

        .grille-container {
          background: rgba(26, 26, 46, 0.95);
          padding: 15px;
          border-radius: 10px;
          border: 1px solid #3b82f6;
          display: flex;
          justify-content: center;
          overflow: auto;
          max-height: 60vh;
        }

        .legend {
          display: flex;
          justify-content: center;
          gap: 25px;
          padding: 10px 15px;
          background: rgba(26, 26, 46, 0.95);
          border-radius: 8px;
          border: 1px solid #3b82f6;
          font-size: 0.85rem;
        }

        .legend-item {
          display: flex;
          align-items: center;
          gap: 8px;
        }

        .legend-gradient {
          width: 70px;
          height: 14px;
          border-radius: 3px;
          background: linear-gradient(90deg, #3b82f6, #7CB342, #E8B931);
        }

        .stats-panel {
          flex: 0 0 260px;
        }

        .stats-time {
          display: flex;
          flex-wrap: wrap;
          gap: 8px;
          justify-content: space-between;
          background: #0a0a14;
          padding: 10px;
          border-radius: 8px;
          margin-bottom: 12px;
          font-family: 'Orbitron', sans-serif;
          font-size: 0.75rem;
        }

        .stats-global {
          display: grid;
          grid-template-columns: 1fr 1fr;
          gap: 8px;
          margin-bottom: 12px;
        }

        .stat-item {
          background: #0a0a14;
          padding: 10px;
          border-radius: 8px;
          text-align: center;
        }

        .stat-label {
          display: block;
          font-size: 0.75rem;
          color: #aaa;
        }

        .stat-value {
          display: block;
          font-family: 'Orbitron', sans-serif;
          font-size: 1.2rem;
          color: #7CB342;
        }

        .biome-stats {
          background: #0a0a14;
          padding: 10px;
          border-radius: 8px;
          margin-bottom: 8px;
          border-left: 3px solid;
        }

        .biome-stats h4 {
          margin: 0 0 6px 0;
          font-size: 0.9rem;
        }

        .biome-stat-row {
          display: flex;
          justify-content: space-between;
          font-size: 0.8rem;
          padding: 2px 0;
          color: #ccc;
        }

        .biome-stat-row span:last-child {
          font-family: 'Orbitron', sans-serif;
          color: #e0e0e0;
        }

        .meteo-display {
          display: flex;
          justify-content: space-between;
          margin-top: 6px;
          font-size: 0.75rem;
        }

        .checkbox-row {
          display: flex;
          align-items: center;
          gap: 8px;
          margin-bottom: 10px;
        }

        .checkbox-row input {
          width: 16px;
          height: 16px;
        }
      `}</style>

      <h1>🌱 Simulation Évolution des Plantes</h1>

      {error && (
        <div className="error-banner">
          ⚠️ {error}
        </div>
      )}

      {showConfig ? (
        <div className="main-layout" style={{ justifyContent: 'center' }}>
          <div className="config-panel">
            <h2>⚙️ Configuration</h2>

            <div className="config-section">
              <h3>🗺️ Grille</h3>
              <ParamSlider
                label="Largeur"
                value={config.dimension[0]}
                onChange={(v) => updateConfig('dimension', [Math.round(v), config.dimension[1]])}
                min={10} max={60} step={5}
              />
              <ParamSlider
                label="Hauteur"
                value={config.dimension[1]}
                onChange={(v) => updateConfig('dimension', [config.dimension[0], Math.round(v)])}
                min={10} max={60} step={5}
              />
            </div>

            <div className="config-section">
              <h3>🏞️ Biomes</h3>
              <div className="biome-toggles">
                {Object.keys(BIOME_COLORS).map(b => (
                  <BiomeToggle
                    key={b}
                    biome={b}
                    selected={config.biomes.includes(b)}
                    onToggle={toggleBiome}
                  />
                ))}
              </div>
            </div>

            <div className="config-section">
              <h3>📅 Saison de départ</h3>
              <div className="saison-select">
                {SAISONS.map(s => (
                  <button
                    key={s}
                    className={`saison-btn ${config.saison_depart === s ? 'selected' : ''}`}
                    onClick={() => updateConfig('saison_depart', s)}
                  >
                    {SAISON_LABELS[s]}
                  </button>
                ))}
              </div>
              <div className="checkbox-row" style={{ marginTop: '10px' }}>
                <input
                  type="checkbox"
                  checked={config.avec_saison}
                  onChange={(e) => updateConfig('avec_saison', e.target.checked)}
                />
                <label>Activer le cycle des saisons</label>
              </div>
            </div>

            <div className="config-section">
              <h3>🌱 Plantes initiales</h3>
              <ParamSlider
                label="Nombre de plantes"
                value={config.params_plantes.nb_plantes_init}
                onChange={(v) => updateConfig('params_plantes.nb_plantes_init', Math.round(v))}
                min={1} max={100} step={1}
              />
              <ParamSlider
                label="Résistance soleil initiale"
                value={config.params_plantes.r_soleil_init}
                onChange={(v) => updateConfig('params_plantes.r_soleil_init', v)}
                min={0} max={2} step={0.1}
              />
            </div>

            <div className="config-section">
              <h3>⚡ Énergie</h3>
              <ParamSlider
                label="Gain max"
                value={config.params_plantes.gain_max}
                onChange={(v) => updateConfig('params_plantes.gain_max', v)}
                min={0.1} max={3} step={0.1}
              />
              <ParamSlider
                label="Alpha (sensibilité stress)"
                value={config.params_plantes.alpha}
                onChange={(v) => updateConfig('params_plantes.alpha', v)}
                min={0.5} max={3} step={0.125}
              />
              <ParamSlider
                label="Énergie max"
                value={config.params_plantes.energie_max}
                onChange={(v) => updateConfig('params_plantes.energie_max', Math.round(v))}
                min={50} max={500} step={50}
              />
              <ParamSlider
                label="Contrainte biologique"
                value={config.params_plantes.contrainte_biologique}
                onChange={(v) => updateConfig('params_plantes.contrainte_biologique', v)}
                min={0} max={1} step={0.05}
              />
              <ParamSlider
                label="Âge max (ticks)"
                value={config.params_plantes.age_max}
                onChange={(v) => updateConfig('params_plantes.age_max', Math.round(v))}
                min={24} max={720} step={24}
              />
            </div>

            <div className="config-section">
              <h3>🧬 Reproduction & Mutation</h3>
              <ParamSlider
                label="k graines"
                value={config.params_plantes.k_graine}
                onChange={(v) => updateConfig('params_plantes.k_graine', Math.round(v))}
                min={1} max={10} step={1}
              />
              <ParamSlider
                label="k vent"
                value={config.params_plantes.k_vent}
                onChange={(v) => updateConfig('params_plantes.k_vent', Math.round(v))}
                min={1} max={10} step={1}
              />
              <ParamSlider
                label="Probabilité mutation"
                value={config.params_plantes.proba_mutation}
                onChange={(v) => updateConfig('params_plantes.proba_mutation', v)}
                min={0} max={1} step={0.05}
              />
              <ParamSlider
                label="Sigma mutation"
                value={config.params_plantes.sigma_mutation}
                onChange={(v) => updateConfig('params_plantes.sigma_mutation', v)}
                min={0.01} max={0.5} step={0.01}
              />
            </div>

            <button className="start-btn" onClick={initSimulation} disabled={loading}>
              {loading ? '⏳ Chargement...' : '▶ Lancer la simulation'}
            </button>
          </div>
        </div>
      ) : (
        <div className="main-layout">
          <div className="simulation-area">
            <div className="controls">
              <button
                className={`control-btn play-btn ${isRunning ? 'paused' : ''}`}
                onClick={() => setIsRunning(!isRunning)}
              >
                {isRunning ? '⏸ Pause' : '▶ Play'}
              </button>
              <button
                className="control-btn step-btn"
                onClick={doTick}
                disabled={isRunning}
              >
                ⏭ Step
              </button>
              <button className="control-btn reset-btn" onClick={resetSimulation}>
                ↺ Config
              </button>

              <div className="speed-control">
                <label>Ticks/step:</label>
                <input
                  type="number"
                  min={1}
                  max={100}
                  value={ticksPerStep}
                  onChange={(e) => setTicksPerStep(Math.max(1, parseInt(e.target.value) || 1))}
                  style={{ width: '50px', background: '#1a1a2e', border: '1px solid #3b82f6', color: '#e0e0e0', borderRadius: '4px', padding: '4px' }}
                />
              </div>

              <div className="speed-control">
                <label>Vitesse:</label>
                <input
                  type="range"
                  min={1}
                  max={100}
                  value={speed}
                  onChange={(e) => setSpeed(parseInt(e.target.value))}
                />
              </div>
            </div>

            <div className="grille-container">
              <GrilleVisu state={state} cellSize={cellSize} />
            </div>

            <div className="legend">
              <div className="legend-item">
                <span>Couleur plante:</span>
                <div className="legend-gradient" />
                <span>🌧️ R.Pluie ← → R.Soleil ☀️</span>
              </div>
            </div>
          </div>

          <StatsPanel state={state} />
        </div>
      )}
    </div>
  );
}