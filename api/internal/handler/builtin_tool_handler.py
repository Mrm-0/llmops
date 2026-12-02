#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@Time     :2026/9/14 08:37
@Author   :314907015@qq.com
@File     :builtin_tool_handler.py
"""
import io
from dataclasses import dataclass

from flask import send_file
from flask_login import login_required
from injector import inject

from internal.service import BuiltinToolService
from pkg.response import success_json


@inject
@dataclass
class BuiltinToolHandler:
    """内置工具处理器"""
    builtin_tool_service: BuiltinToolService

    @login_required
    def get_builtin_tools(self):
        """获取LLMOps中所有的内置工具和提供商信息"""
        builtin_tools = self.builtin_tool_service.get_builtin_tools()
        return success_json(builtin_tools)

    @login_required
    def get_provider_tool(self, provider_name: str, tool_name: str):
        """根据提供商+工具名称获取指定工具的信息"""
        provider_tools = self.builtin_tool_service.get_provider_tool(provider_name, tool_name)
        return success_json(provider_tools)

    def get_provider_icon(self, provider_name: str):
        """根据提供商名称获取icon图标流信息

        注意：此接口不能加@login_required，前端通过<img src>加载图片时
        无法携带Authorization请求头，加鉴权会导致所有图标401加载失败。
        图标仅是提供商logo，公开访问无安全风险。
        """
        icon, mimetype = self.builtin_tool_service.get_provider_icon(provider_name)
        return send_file(io.BytesIO(icon), mimetype)

    @login_required
    def get_categories(self):
        """获取内置提供商的分类信息"""
        categories = self.builtin_tool_service.get_categories()
        return success_json(categories)
