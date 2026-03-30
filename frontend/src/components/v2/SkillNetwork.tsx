import { useEffect, useRef } from 'react';
import * as echarts from 'echarts';
import styles from './SkillNetwork.module.css';

interface Node {
  id: string;
  name: string;
  category: string;
  is_center?: boolean;
  symbolSize?: number;
}

interface Edge {
  source: string;
  target: string;
  weight: number;
}

interface SkillNetworkProps {
  nodes: Node[];
  edges: Edge[];
  center: string;
}

// 分类颜色映射
const categoryColors: Record<string, string> = {
  语言: '#00d4ff',
  前端: '#7c3aed',
  后端: '#f59e0b',
  数据库: '#10b981',
  大数据: '#ec4899',
  AI: '#8b5cf6',
  运维: '#ef4444',
  其他: '#6b7280',
};

export default function SkillNetwork({ nodes, edges, center }: SkillNetworkProps) {
  const chartRef = useRef<HTMLDivElement>(null);
  const chartInstance = useRef<echarts.ECharts | null>(null);

  useEffect(() => {
    if (!chartRef.current || nodes.length === 0) return;

    chartInstance.current = echarts.init(chartRef.current);

    // 处理节点数据
    const processedNodes = nodes.map((node) => ({
      ...node,
      symbolSize: node.is_center ? 60 : 30 + Math.random() * 20,
      itemStyle: {
        color: categoryColors[node.category] || '#6b7280',
        borderColor: node.is_center ? '#fff' : 'transparent',
        borderWidth: node.is_center ? 3 : 0,
        shadowBlur: node.is_center ? 20 : 10,
        shadowColor: categoryColors[node.category] || '#6b7280',
      },
      label: {
        show: true,
        position: 'bottom' as const,
        color: node.is_center ? '#00d4ff' : '#fff',
        fontSize: node.is_center ? 16 : 12,
        fontWeight: (node.is_center ? 'bold' : 'normal') as 'bold' | 'normal',
      },
    }));

    // 处理边数据
    const processedEdges = edges.map((edge) => ({
      source: edge.source,
      target: edge.target,
      value: edge.weight,
      lineStyle: {
        width: Math.sqrt(edge.weight) / 2,
        color: 'source',
        curveness: 0.2,
      },
    }));

    const option: echarts.EChartsOption = {
      backgroundColor: 'transparent',
      tooltip: {
        backgroundColor: 'rgba(10, 10, 20, 0.9)',
        borderColor: '#00d4ff',
        borderWidth: 1,
        textStyle: {
          color: '#fff',
        },
        formatter: (params: any) => {
          if (params.dataType === 'node') {
            const node = params.data;
            return `
              <div style="padding: 8px;">
                <div style="font-weight: bold; color: #00d4ff; margin-bottom: 4px;">${node.name}</div>
                <div>分类: ${node.category}</div>
                ${node.is_center ? '<div style="color: #f59e0b;">★ 中心技能</div>' : ''}
              </div>
            `;
          }
          if (params.dataType === 'edge') {
            return `
              <div style="padding: 8px;">
                <div>${params.data.source} → ${params.data.target}</div>
                <div>关联强度: ${params.data.value}</div>
              </div>
            `;
          }
          return '';
        },
      },
      legend: {
        data: Object.keys(categoryColors),
        textStyle: {
          color: '#fff',
        },
        bottom: 20,
      },
      series: [
        {
          type: 'graph',
          layout: 'force',
          data: processedNodes,
          links: processedEdges,
          categories: Object.keys(categoryColors).map((name) => ({
            name,
            itemStyle: {
              color: categoryColors[name],
            },
          })),
          roam: true,
          draggable: true,
          force: {
            repulsion: 800,
            gravity: 0.1,
            edgeLength: [50, 200],
            layoutAnimation: true,
          },
          emphasis: {
            focus: 'adjacency',
            lineStyle: {
              width: 8,
            },
          },
          lineStyle: {
            color: 'source',
            curveness: 0.2,
            opacity: 0.6,
          },
        },
      ],
    };

    chartInstance.current.setOption(option);

    // 响应式
    const handleResize = () => {
      chartInstance.current?.resize();
    };
    window.addEventListener('resize', handleResize);

    return () => {
      window.removeEventListener('resize', handleResize);
      chartInstance.current?.dispose();
    };
  }, [nodes, edges, center]);

  return (
    <div className={styles.container}>
      <div className={styles.header}>
        <span className={styles.centerLabel}>中心技能</span>
        <span className={styles.centerValue}>{center}</span>
      </div>
      <div ref={chartRef} className={styles.chart} />
    </div>
  );
}
