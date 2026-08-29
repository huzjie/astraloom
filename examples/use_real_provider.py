# -*- coding: utf-8 -*-
"""示例：接入真实大模型 Provider。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from astraloom.providers import get_provider

# 配置环境变量：ASTRALOOM__PROVIDERS__DEFAULT=deepseek 等
provider = get_provider("deepseek", {"api_key": os.environ.get("DEEPSEEK_API_KEY", "")})
print(provider.complete("用一句话介绍你自己"))
