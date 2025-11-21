from rest_framework import serializers

class TechnicalAnalysisSerializer(serializers.Serializer):
    ticker = serializers.CharField()
    period = serializers.CharField()
    accuracy = serializers.FloatField()
    
    # Latest indicators
    rsi_value = serializers.FloatField()
    ema14 = serializers.FloatField()
    ema50 = serializers.FloatField()
    macd = serializers.FloatField()
    bb_upper = serializers.FloatField()
    bb_lower = serializers.FloatField()
    adx_value = serializers.FloatField()
    
    # Support/Resistance
    last_support = serializers.FloatField()
    last_resistance = serializers.FloatField()
    diff_support = serializers.FloatField()
    diff_resistance = serializers.FloatField()
    
    # Model insights
    model_accuracy = serializers.FloatField()
    key_indicators = serializers.CharField()
    recommendation = serializers.CharField()
    
    # Charts data (as JSON)
    price_data = serializers.JSONField()
    rsi_data = serializers.JSONField()
    macd_data = serializers.JSONField()
    adx_data = serializers.JSONField()
    feature_importance = serializers.JSONField()
    confusion_matrix = serializers.JSONField()


class FinancialAnalysisSerializer(serializers.Serializer):
    ticker = serializers.CharField()
    
    # Ratios
    ratios = serializers.DictField()
    
    # Growth metrics
    revenue_growth = serializers.FloatField(allow_null=True)
    net_income_growth = serializers.FloatField(allow_null=True)
    eps_growth = serializers.FloatField(allow_null=True)
    operating_margin = serializers.FloatField(allow_null=True)
    
    # Balance sheet
    balance_sheet_metrics = serializers.DictField()
    
    # Cash flow
    cash_flow_metrics = serializers.DictField()
    
    # Statements (as arrays for tables)
    income_statement = serializers.JSONField()
    balance_sheet = serializers.JSONField()
    cash_flow = serializers.JSONField()
    historical_data = serializers.JSONField()
    
    # Other fundamentals
    other_fundamentals = serializers.DictField()
    
    # Chart data
    ratios_chart = serializers.JSONField()
    growth_chart = serializers.JSONField()
    balance_pie_chart = serializers.JSONField()
    historical_trends = serializers.JSONField()


class ValuationSerializer(serializers.Serializer):
    ticker = serializers.CharField()
    
    # Valuation models
    valuations = serializers.DictField()
    
    # Assumptions
    assumptions = serializers.DictField()
    
    # Missing data warnings
    missing_data = serializers.ListField(child=serializers.CharField())
    
    # Current price for comparison
    current_price = serializers.FloatField()
    
    # Chart data
    valuation_chart = serializers.JSONField()


class StockQuerySerializer(serializers.Serializer):
    start_date = serializers.DateField(required=False)
    end_date = serializers.DateField(required=False)
