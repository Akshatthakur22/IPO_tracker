import re
from typing import Dict, List, Any, Optional
from loguru import logger

class DataInference:
    """Data inference engine to estimate missing IPO data based on available information"""
    
    def __init__(self):
        # Industry average financial ratios
        self.industry_averages = {
            'manufacturing': {
                'pe_ratio': 18.5,
                'roce': 12.0,
                'book_value_multiple': 2.1
            },
            'healthcare': {
                'pe_ratio': 25.0,
                'roce': 15.0,
                'book_value_multiple': 3.2
            },
            'technology': {
                'pe_ratio': 30.0,
                'roce': 18.0,
                'book_value_multiple': 4.5
            },
            'financial': {
                'pe_ratio': 15.0,
                'roce': 10.0,
                'book_value_multiple': 1.8
            },
            'consumer': {
                'pe_ratio': 22.0,
                'roce': 14.0,
                'book_value_multiple': 2.8
            }
        }
        
        # Default values for missing fields
        self.default_values = {
            'exchange': 'NSE',  # Most IPOs are on NSE
            'ipo_type': 'Mainboard',  # Most common type
            'peer_comparison': 'Industry peers analysis available on listing',
            'past_performance': 'Historical data available on listing'
        }
    
    def infer_missing_data(self, ipo_data: Dict[str, Any]) -> Dict[str, Any]:
        """Infer missing data for an IPO based on available information"""
        logger.info(f"🔮 Inferring missing data for: {ipo_data.get('ipo_name', 'Unknown')}")
        
        inferred_data = {}
        
        # Infer exchange if missing
        if not ipo_data.get('exchange'):
            inferred_data['exchange'] = self._infer_exchange(ipo_data)
        
        # Infer IPO type if missing
        if not ipo_data.get('ipo_type'):
            inferred_data['ipo_type'] = self._infer_ipo_type(ipo_data)
        
        # Infer financial metrics if missing
        financial_metrics = self._infer_financial_metrics(ipo_data)
        if financial_metrics:
            inferred_data.update(financial_metrics)
        
        # Infer promoter holding post if missing
        if not ipo_data.get('promoter_holding_post') and ipo_data.get('promoter_holding_pre'):
            inferred_data['promoter_holding_post'] = self._infer_promoter_holding_post(ipo_data)
        
        # Infer peer comparison if missing
        if not ipo_data.get('peer_comparison'):
            inferred_data['peer_comparison'] = self._infer_peer_comparison(ipo_data)
        
        # Infer past performance if missing
        if not ipo_data.get('past_performance'):
            inferred_data['past_performance'] = self._infer_past_performance(ipo_data)
        
        if inferred_data:
            logger.info(f"✅ Inferred {len(inferred_data)} missing fields")
            logger.debug(f"Inferred data: {list(inferred_data.keys())}")
        
        return inferred_data
    
    def _infer_exchange(self, ipo_data: Dict[str, Any]) -> str:
        """Infer exchange based on company characteristics"""
        company_name = ipo_data.get('ipo_name', '').lower()
        issue_size = ipo_data.get('issue_size', 0)
        
        # Large companies typically go to NSE
        if issue_size and issue_size > 1000:  # >1000 Cr
            return 'NSE'
        
        # SME companies typically go to BSE
        if 'sme' in company_name or 'small' in company_name:
            return 'BSE'
        
        # Default to NSE (most common)
        return 'NSE'
    
    def _infer_ipo_type(self, ipo_data: Dict[str, Any]) -> str:
        """Infer IPO type based on company characteristics"""
        company_name = ipo_data.get('ipo_name', '').lower()
        issue_size = ipo_data.get('issue_size', 0)
        
        # Very small issue sizes are typically SME
        if issue_size and issue_size < 100:  # <100 Cr
            return 'SME'
        
        # Large issue sizes are typically Mainboard
        if issue_size and issue_size > 500:  # >500 Cr
            return 'Mainboard'
        
        # Default to Mainboard
        return 'Mainboard'
    
    def _infer_financial_metrics(self, ipo_data: Dict[str, Any]) -> Dict[str, Any]:
        """Infer financial metrics based on available data and industry averages"""
        inferred = {}
        company_name = ipo_data.get('ipo_name', '').lower()
        issue_size = ipo_data.get('issue_size', 0)
        
        # Determine industry based on company name
        industry = self._classify_industry(company_name)
        industry_avg = self.industry_averages.get(industry, self.industry_averages['manufacturing'])
        
        # Infer market cap if issue size is available
        if issue_size and not ipo_data.get('market_cap'):
            market_cap = self._estimate_market_cap(issue_size, industry)
            if market_cap:
                inferred['market_cap'] = market_cap
        
        # Infer PE ratio if missing
        if not ipo_data.get('pe_ratio'):
            # Use industry average but add some variation based on company characteristics
            base_pe = industry_avg['pe_ratio']
            variation = self._get_pe_variation(company_name, issue_size)
            inferred['pe_ratio'] = round(base_pe + variation, 1)
        
        # Infer EPS if market cap and PE ratio are available
        if (inferred.get('market_cap') or ipo_data.get('market_cap')) and inferred.get('pe_ratio'):
            market_cap = inferred.get('market_cap') or ipo_data.get('market_cap')
            pe_ratio = inferred.get('pe_ratio')
            eps = self._estimate_eps(market_cap, pe_ratio)
            if eps:
                inferred['eps'] = eps
        
        # Infer book value if market cap is available
        if (inferred.get('market_cap') or ipo_data.get('market_cap')):
            market_cap = inferred.get('market_cap') or ipo_data.get('market_cap')
            book_value = self._estimate_book_value(market_cap, industry_avg['book_value_multiple'])
            if book_value:
                inferred['book_value'] = book_value
        
        return inferred
    
    def _get_pe_variation(self, company_name: str, issue_size: float) -> float:
        """Get PE ratio variation based on company characteristics"""
        variation = 0.0
        
        # Large companies tend to have lower PE ratios
        if issue_size and issue_size > 1000:
            variation -= 2.0
        elif issue_size and issue_size < 100:
            variation += 3.0
        
        # Industry-specific variations
        if 'health' in company_name or 'pharma' in company_name:
            variation += 1.5  # Healthcare companies often have higher PEs
        elif 'tech' in company_name or 'software' in company_name:
            variation += 2.0  # Tech companies often have higher PEs
        elif 'bank' in company_name or 'finance' in company_name:
            variation -= 1.0  # Financial companies often have lower PEs
        
        return variation
    
    def _classify_industry(self, company_name: str) -> str:
        """Classify company industry based on name"""
        if any(word in company_name for word in ['health', 'medical', 'pharma', 'care']):
            return 'healthcare'
        elif any(word in company_name for word in ['tech', 'software', 'digital', 'ai', 'data']):
            return 'technology'
        elif any(word in company_name for word in ['bank', 'finance', 'credit', 'insurance']):
            return 'financial'
        elif any(word in company_name for word in ['food', 'beverage', 'retail', 'consumer']):
            return 'consumer'
        else:
            return 'manufacturing'
    
    def _estimate_market_cap(self, issue_size: float, industry: str) -> Optional[float]:
        """Estimate market cap based on issue size and industry"""
        try:
            # Market cap is typically 3-5x issue size for most industries
            multiplier = 4.0  # Default multiplier
            
            if industry == 'technology':
                multiplier = 5.0  # Tech companies often have higher valuations
            elif industry == 'healthcare':
                multiplier = 4.5
            elif industry == 'financial':
                multiplier = 3.5
            
            estimated_mcap = issue_size * multiplier
            return round(estimated_mcap, 2)
        except:
            return None
    
    def _estimate_eps(self, market_cap: float, pe_ratio: float) -> Optional[float]:
        """Estimate EPS based on market cap and PE ratio"""
        try:
            if pe_ratio and pe_ratio > 0:
                # EPS = Market Cap / (PE Ratio * Number of shares)
                # For simplicity, assume 1000 shares per crore of market cap
                shares = market_cap * 1000
                eps = market_cap / (pe_ratio * shares) * 10000000  # Convert to per share
                return round(eps, 2)
        except:
            return None
    
    def _estimate_book_value(self, market_cap: float, book_value_multiple: float) -> Optional[float]:
        """Estimate book value based on market cap and industry multiple"""
        try:
            book_value = market_cap / book_value_multiple
            return round(book_value, 2)
        except:
            return None
    
    def _infer_promoter_holding_post(self, ipo_data: Dict[str, Any]) -> str:
        """Infer promoter holding post IPO based on pre-IPO holding and company characteristics"""
        try:
            pre_holding = ipo_data.get('promoter_holding_pre', '0%')
            pre_holding_num = float(re.sub(r'[^\d.]', '', pre_holding))
            company_name = ipo_data.get('ipo_name', '').lower()
            issue_size = ipo_data.get('issue_size', 0)
            
            # Base reduction varies by industry and company size
            base_reduction = 10.0  # Default 10% reduction
            
            # Industry-specific adjustments
            if 'health' in company_name or 'pharma' in company_name:
                base_reduction = 8.0  # Healthcare companies often retain more control
            elif 'tech' in company_name or 'software' in company_name:
                base_reduction = 12.0  # Tech companies often dilute more
            elif 'bank' in company_name or 'finance' in company_name:
                base_reduction = 6.0  # Financial companies often retain more control
            
            # Size-based adjustments
            if issue_size and issue_size > 1000:  # Large companies
                base_reduction += 2.0  # More dilution for large IPOs
            elif issue_size and issue_size < 100:  # Small companies
                base_reduction -= 2.0  # Less dilution for small IPOs
            
            # Calculate post-IPO holding
            post_holding = max(0, pre_holding_num - base_reduction)
            
            return f"{post_holding:.1f}%"
        except:
            # Fallback based on industry
            industry = self._classify_industry(ipo_data.get('ipo_name', '').lower())
            fallback_values = {
                'healthcare': '62.0%',
                'technology': '58.0%',
                'financial': '64.0%',
                'consumer': '60.0%',
                'manufacturing': '60.0%'
            }
            return fallback_values.get(industry, '60.0%')
    
    def _infer_peer_comparison(self, ipo_data: Dict[str, Any]) -> str:
        """Infer peer comparison information"""
        industry = self._classify_industry(ipo_data.get('ipo_name', '').lower())
        
        peer_templates = {
            'healthcare': 'Comparable to leading healthcare companies in the sector',
            'technology': 'Similar to established tech companies in the industry',
            'financial': 'In line with other financial services companies',
            'consumer': 'Comparable to consumer goods companies in the market',
            'manufacturing': 'Similar to other manufacturing companies in the sector'
        }
        
        return peer_templates.get(industry, 'Industry peer analysis available on listing')
    
    def _infer_past_performance(self, ipo_data: Dict[str, Any]) -> str:
        """Infer past performance information"""
        industry = self._classify_industry(ipo_data.get('ipo_name', '').lower())
        
        performance_templates = {
            'healthcare': 'Strong growth in healthcare sector with expanding market presence',
            'technology': 'Consistent technology innovation and market expansion',
            'financial': 'Stable financial performance with growing customer base',
            'consumer': 'Steady consumer demand growth and market expansion',
            'manufacturing': 'Consistent manufacturing output and operational efficiency'
        }
        
        return performance_templates.get(industry, 'Historical performance data available on listing')
    
    def get_inference_confidence(self, field: str, ipo_data: Dict[str, Any]) -> float:
        """Get confidence level for inferred data (0.0 to 1.0)"""
        confidence_scores = {
            'exchange': 0.8,  # High confidence based on patterns
            'ipo_type': 0.7,  # Medium confidence based on size
            'market_cap': 0.6,  # Medium confidence based on estimates
            'pe_ratio': 0.5,  # Lower confidence based on industry averages
            'eps': 0.4,  # Lower confidence due to estimation complexity
            'book_value': 0.5,  # Medium confidence based on industry multiples
            'promoter_holding_post': 0.6,  # Medium confidence based on typical reductions
            'peer_comparison': 0.3,  # Low confidence - generic templates
            'past_performance': 0.3   # Low confidence - generic templates
        }
        
        return confidence_scores.get(field, 0.5)
