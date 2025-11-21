from django.urls import path

from .views import (
    MarketDataView,
    MarketNewsView,
    TechnicalAnalysisView,
    # TechnicalAnalysisAgentView,
    FinancialAnalysisView,
    ValuationView,
    StockSuggestAPIView,
    MultiAgentAnalysisAPIView,
    InstitutionalAgentsView
    # InstitutionalAnalysisView    
    # RiskManagementView,
    # InstitutionalAnalysisAPIView,
    # DebateView,
    # FullStockDecisionView,
)

urlpatterns = [
    path("<str:ticker>/technical/", TechnicalAnalysisView.as_view(), name="technical"),
    path("<str:ticker>/financial/", FinancialAnalysisView.as_view(), name="financial"),
    path("<str:ticker>/valuation/", ValuationView.as_view(), name="valuation"),
    path("lookup/", StockSuggestAPIView.as_view(), name="lookup"),
    path("<str:ticker>/agent/technical/", MultiAgentAnalysisAPIView.as_view(), name="ai-agents"),
    path("<str:ticker>/agent/institutional/", InstitutionalAgentsView.as_view(), name="institutional-analysis"),
    # path("<str:ticker>/agent/institutional/", InstitutionalAnalysisView.as_view(), name="institutional-analysis"),
    path('<str:ticker>/market-news/', MarketNewsView.as_view(), name='market-news'),
    path('<str:ticker>/market-data/', MarketDataView.as_view(), name='market-data'),
]
