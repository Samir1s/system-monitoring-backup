import { AreaChart, Area, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts';
import { FlowData } from '@/types';
import { Activity } from 'lucide-react';

export function AttackChart({ data }: { data: FlowData[] }) {
    // Generate initial blank data if empty
    const initialData = Array(50).fill(0).map((_, i) => ({
        name: i,
        risk: 0,
        confidence: 0
    }));

    // Merge real data and SCALING IT (Assuming risk_score is 0-1, mapping to 0-100)
    const realData = data.slice(-50).map((d, i) => ({
        name: i,
        risk: d.risk_score > 1 ? d.risk_score : d.risk_score * 100, // Normalize to 0-100
        confidence: d.confidence * 100
    }));

    // If real data is small, append it to the end
    const chartData = realData.length < 50
        ? [...initialData.slice(realData.length), ...realData]
        : realData;

    return (
        <div className="h-full w-full relative">
            {/* Embedded Header for better UX - Floating above chart */}
            <div className="absolute top-4 left-6 z-20 flex flex-col pointer-events-none">
                <div className="flex items-center gap-2 text-amber-500">
                    <Activity className="w-4 h-4 drop-shadow-[0_0_8px_rgba(245,158,11,0.8)]" />
                    <h3 className="text-sm font-bold tracking-widest uppercase text-white drop-shadow-md">Threat Velocity</h3>
                </div>
                <span className="text-[10px] text-zinc-400 font-mono tracking-wider mt-0.5">REAL-TIME ANOMALY DETECTION</span>
            </div>

            {/* Chart Area - Full Bleed */}
            <div className="absolute inset-0">
                <ResponsiveContainer width="100%" height="100%">
                    <AreaChart data={chartData} margin={{ top: 0, right: 0, left: 0, bottom: 0 }}>
                        <defs>
                            <linearGradient id="riskGradient" x1="0" y1="0" x2="0" y2="1">
                                <stop offset="0%" stopColor="#f59e0b" stopOpacity={0.5} />
                                <stop offset="50%" stopColor="#f59e0b" stopOpacity={0.2} />
                                <stop offset="100%" stopColor="#f59e0b" stopOpacity={0} />
                            </linearGradient>
                            {/* Neon Glow Filter */}
                            <filter id="neonGlow" height="200%" width="200%" x="-50%" y="-50%">
                                <feGaussianBlur stdDeviation="4" result="coloredBlur" />
                                <feMerge>
                                    <feMergeNode in="coloredBlur" />
                                    <feMergeNode in="SourceGraphic" />
                                </feMerge>
                            </filter>
                        </defs>
                        <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" vertical={false} />
                        <XAxis dataKey="name" hide />
                        <YAxis domain={[0, 100]} hide />
                        <Tooltip
                            contentStyle={{
                                backgroundColor: 'rgba(9, 9, 11, 0.9)',
                                backdropFilter: 'blur(8px)',
                                borderColor: 'rgba(255,255,255,0.1)',
                                fontSize: '12px',
                                borderRadius: '4px',
                                boxShadow: '0 4px 12px rgba(0,0,0,0.5)'
                            }}
                            itemStyle={{ color: '#e4e4e7' }}
                            labelStyle={{ display: 'none' }}
                            cursor={{ stroke: '#f59e0b', strokeWidth: 1, strokeDasharray: '4 4' }}
                        />
                        <Area
                            type="monotone"
                            dataKey="risk"
                            stroke="#f59e0b"
                            strokeWidth={3}
                            fill="url(#riskGradient)"
                            filter="url(#neonGlow)"
                            isAnimationActive={true}
                            animationDuration={1000}
                        />
                    </AreaChart>
                </ResponsiveContainer>
            </div>

            {/* Subtle Vignette for depth */}
            <div className="absolute inset-0 bg-[radial-gradient(circle_at_center,transparent_0%,rgba(0,0,0,0.4)_100%)] pointer-events-none" />
        </div>
    );
}
