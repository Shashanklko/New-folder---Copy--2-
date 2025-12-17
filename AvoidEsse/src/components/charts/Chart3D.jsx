import React, { useEffect, useRef } from 'react';
import * as echarts from 'echarts';
import 'echarts-gl';

// Import echarts-gl properly
try {
  require('echarts-gl');
} catch (e) {
  console.warn('echarts-gl not available, using fallback');
}

export default function Chart3D({ data = [] }) {
  const chartRef = useRef(null);
  const chartInstance = useRef(null);

  useEffect(() => {
    if (!chartRef.current) return;

    // Initialize chart
    if (!chartInstance.current) {
      chartInstance.current = echarts.init(chartRef.current);
    }

    // Prepare 3D data
    const chartData = data.length > 0
      ? data.map((item, index) => [
        index, // x: district index
        item.outbreakRiskScore * 100, // y: risk score
        item.hospitalCaseCount || 0, // z: case count
        item.district, // district name
        item.outbreakRiskScore, // risk value
      ])
      : [[0, 0, 0, 'No Data', 0]];

    const districts = data.length > 0 ? data.map(d => d.district) : ['No Data'];

    const option = {
      backgroundColor: 'transparent',
      tooltip: {
        trigger: 'item',
        formatter: (params) => {
          if (params.data && params.data.length >= 5) {
            return `
              <div style="padding: 8px;">
                <strong>${params.data[3]}</strong><br/>
                Risk Score: ${params.data[4].toFixed(2)}<br/>
                Cases: ${params.data[2]}<br/>
                Risk %: ${params.data[1].toFixed(1)}%
              </div>
            `;
          }
          return '';
        },
      },
      visualMap: {
        show: true,
        dimension: 1, // Map color based on risk score
        min: 0,
        max: 100,
        inRange: {
          color: ['#10b981', '#f59e0b', '#ef4444'], // green -> yellow -> red
        },
        calculable: true,
        text: ['High Risk', 'Low Risk'],
        textStyle: {
          color: '#64748b',
        },
      },
      xAxis3D: {
        type: 'category',
        data: districts,
        name: 'District',
        nameTextStyle: {
          color: '#64748b',
        },
        axisLabel: {
          color: '#64748b',
          rotate: 45,
        },
      },
      yAxis3D: {
        type: 'value',
        name: 'Risk Score (%)',
        nameTextStyle: {
          color: '#64748b',
        },
        axisLabel: {
          color: '#64748b',
        },
      },
      zAxis3D: {
        type: 'value',
        name: 'Case Count',
        nameTextStyle: {
          color: '#64748b',
        },
        axisLabel: {
          color: '#64748b',
        },
      },
      grid3D: {
        boxWidth: 200,
        boxDepth: 80,
        boxHeight: 100,
        light: {
          main: {
            intensity: 1.2,
            shadow: true,
          },
          ambient: {
            intensity: 0.3,
          },
        },
        viewControl: {
          projection: 'perspective',
          autoRotate: true,
          autoRotateSpeed: 10,
          distance: 200,
          alpha: 30,
          beta: 40,
        },
      },
      series: [
        {
          type: 'scatter3D',
          data: chartData,
          symbolSize: (data) => {
            // Size based on case count
            return Math.max(10, Math.min(50, data[2] / 5));
          },
          itemStyle: {
            opacity: 0.8,
            borderWidth: 2,
            borderColor: '#fff',
          },
          emphasis: {
            itemStyle: {
              opacity: 1,
              borderWidth: 3,
            },
          },
        },
      ],
    };

    chartInstance.current.setOption(option);

    // Handle window resize
    const handleResize = () => {
      chartInstance.current?.resize();
    };
    window.addEventListener('resize', handleResize);

    return () => {
      window.removeEventListener('resize', handleResize);
    };
  }, [data]);

  return (
    <div className="w-full h-96 rounded-xl overflow-hidden bg-white/50 dark:bg-gray-800/50 backdrop-blur-sm">
      <div ref={chartRef} style={{ width: '100%', height: '100%' }} />
    </div>
  );
}

