export interface FlowData {
    risk_score: number;
    is_attack: number;
    anomaly: number;
    confidence: number;
    explanation?: string;
    features: Record<string, number | string>;
}
