package com.charles.copilotfabric.api.configuration;

import com.alibaba.nacos.api.NacosFactory;
import com.alibaba.nacos.api.config.ConfigService;
import com.alibaba.nacos.api.exception.NacosException;
import org.springframework.stereotype.Component;

import java.util.Properties;

/** Production {@link ConfigServiceFactory} backed by the Nacos client. */
@Component
public class NacosConfigServiceFactory implements ConfigServiceFactory {

    @Override
    public ConfigService create(Properties properties) throws NacosException {
        return NacosFactory.createConfigService(properties);
    }
}
