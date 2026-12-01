package com.charles.copilotfabric.api.configuration;

import com.alibaba.nacos.api.config.ConfigService;
import com.alibaba.nacos.api.exception.NacosException;

import java.util.Properties;

/**
 * Seam for creating Nacos {@link ConfigService} instances so unit tests can
 * run without a Nacos server.
 */
public interface ConfigServiceFactory {
    ConfigService create(Properties properties) throws NacosException;
}
