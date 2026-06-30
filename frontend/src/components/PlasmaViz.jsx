import React from 'react';
import Plot from 'react-plotly.js';

const PlasmaViz = ({ data }) => {
    const profileData = data[data.length - 1] || {};

    return(
        <div className="plasma-viz">
            <h3>Plasma Profiles</h3>
            <Plot
              data={[
                {
                    x: [0, 1,2, 3, 4, 5, 6],
                    y: [0, 0.2, 0.8, 1.2, 0.9, 0.4, 0],
                    type: 'scatter',
                    mode: 'lines',
                    name: 'T_e (keV)',
                    line: { color: '#ff66b6b', width: 4 }
                },
                {
                    x: [0, 1, 2, 3, 4, 5, 6],
                    y: [0, 0.1, 0.6, 0.9, 0.7, 0.3, 0],
                    type: 'scatter',
                    mode: 'lines',
                    name: 'n_e (10²⁰ m⁻³)',
                    line: { color: '#4ecdc4', width: 4 }
                }
              ]}
              layout={{
                width: 400,
                height: 300,
                margin: { l: 40, r: 20, t: 20, b: 40 },
                showlegend: true,
                legend: {x: 0, y: 1 }
              }}
            />
        </div>
    );
};

export default PlasmaViz;