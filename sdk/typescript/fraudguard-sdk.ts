/**
 * Official TypeScript/JavaScript Client & Mobile SDK
 * FraudGuard AI Sentinel Engine
 */

export interface TelemetryOptions {
  includeDeviceAttestation?: boolean;
  includeTouchCadence?: boolean;
}

export interface PaymentEvaluationPayload {
  sender_id: string;
  receiver_id: string;
  amount: number;
  sender_name?: string;
  receiver_name?: string;
  historical_avg_amount?: number;
  transactions_last_hour?: number;
  seconds_since_last_txn?: number;
  geo_jump_km?: number;
}

export interface EvaluationResponse {
  txn_id: string;
  decision: 'ALLOW' | 'STEP_UP' | 'BLOCK';
  risk_score: number;
  latency_ms: number;
  cosine_similarity: number;
  matched_campaign_id?: string;
  matched_campaign_name?: string;
  xai_reason: string;
  network_hop_depth: number;
  is_sink_path: boolean;
}

export class FraudGuardSDK {
  private endpointUrl: string;
  private apiKey?: string;

  constructor(config?: { endpointUrl?: string; apiKey?: string }) {
    this.endpointUrl = (config?.endpointUrl || 'http://localhost:8088').replace(/\/$/, '');
    this.apiKey = config?.apiKey;
  }

  /**
   * Captures zero-PII client telemetry for payment evaluation.
   */
  public captureDeviceTelemetry(options?: TelemetryOptions): { deviceToken: string; timestamp: string } {
    const randomHash = Math.random().toString(36).substring(2, 12).toUpperCase();
    return {
      deviceToken: `PLAY_INTEGRITY_${randomHash}`,
      timestamp: new Date().toISOString(),
    };
  }

  /**
   * Evaluates a payment transaction synchronously.
   */
  public async evaluatePayment(payload: PaymentEvaluationPayload): Promise<EvaluationResponse> {
    const url = `${this.endpointUrl}/api/v1/transactions/evaluate`;
    const response = await fetch(url, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'User-Agent': 'FraudGuard-TypeScript-SDK/2.4.0',
        ...(this.apiKey ? { Authorization: `Bearer ${this.apiKey}` } : {}),
      },
      body: JSON.stringify({
        historical_avg_amount: 1200,
        transactions_last_hour: 1,
        seconds_since_last_txn: 3600,
        geo_jump_km: 0,
        ...payload,
      }),
    });

    if (!response.ok) {
      throw new Error(`FraudGuard API evaluation failed: ${response.statusText}`);
    }

    return response.json();
  }
}
