"""
工艺数据清洗模块
Process Data Cleaning for Manufacturing

功能：自动化清洗工艺参数数据，检测异常值、缺失值
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ProcessDataCleaner:
    """工艺数据清洗器"""
    
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
        self.report = {}
    
    def detect_missing_values(self) -> Dict:
        """检测缺失值"""
        missing = self.df.isnull().sum()
        missing_pct = (missing / len(self.df) * 100).round(2)
        
        result = {
            col: {"count": int(count), "percentage": float(pct)}
            for col, count, pct in zip(missing.index, missing.values, missing_pct.values)
            if count > 0
        }
        logger.info(f"检测到 {len(result)} 列存在缺失值")
        return result
    
    def detect_outliers_iqr(self, columns: List[str], threshold: float = 1.5) -> Dict:
        """基于 IQR 方法检测异常值"""
        outliers = {}
        for col in columns:
            if col not in self.df.columns:
                continue
            Q1 = self.df[col].quantile(0.25)
            Q3 = self.df[col].quantile(0.75)
            IQR = Q3 - Q1
            lower = Q1 - threshold * IQR
            upper = Q3 + threshold * IQR
            
            outlier_mask = (self.df[col] < lower) | (self.df[col] > upper)
            count = outlier_mask.sum()
            if count > 0:
                outliers[col] = {
                    "count": int(count),
                    "percentage": float(count / len(self.df) * 100),
                    "bounds": (float(lower), float(upper))
                }
        return outliers
    
    def auto_clean(self, strategy: str = "drop") -> pd.DataFrame:
        """
        自动清洗策略
        strategy: 'drop' | 'mean' | 'median'
        """
        df_clean = self.df.copy()
        
        # 处理缺失值
        for col in df_clean.columns:
            if df_clean[col].isnull().any():
                if strategy == "drop":
                    df_clean = df_clean.dropna(subset=[col])
                elif strategy == "mean":
                    df_clean[col].fillna(df_clean[col].mean(), inplace=True)
                elif strategy == "median":
                    df_clean[col].fillna(df_clean[col].median(), inplace=True)
        
        logger.info(f"清洗完成，剩余 {len(df_clean)} 行数据")
        return df_clean
    
    def generate_report(self) -> str:
        """生成数据质量报告"""
        report = {
            "total_rows": len(self.df),
            "total_columns": len(self.df.columns),
            "missing_values": self.detect_missing_values(),
            "duplicate_rows": int(self.df.duplicated().sum()),
        }
        return str(report)


if __name__ == "__main__":
    # Demo: 生成模拟工艺数据
    data = {
        "温度": [800, 820, 810, 900, 815, 805, np.nan, 825],
        "压力": [10.5, 10.2, 10.3, 15.0, 10.4, 10.1, 10.6, np.nan],
        "良品率": [0.95, 0.93, 0.94, 0.70, 0.96, 0.94, 0.93, 0.95]
    }
    df = pd.DataFrame(data)
    
    cleaner = ProcessDataCleaner(df)
    print("缺失值检测:", cleaner.detect_missing_values())
    print("异常值检测:", cleaner.detect_outliers_iqr(["温度", "压力", "良品率"]))
    print("清洗报告:", cleaner.generate_report())
