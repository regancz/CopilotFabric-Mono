package com.charles.copilotfabric.api.configuration;

import com.alibaba.nacos.api.NacosFactory;
import com.alibaba.nacos.api.PropertyKeyConst;
import com.alibaba.nacos.api.config.ConfigService;
import com.alibaba.nacos.api.exception.NacosException;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

import java.util.Properties;

/**
 * Shared Nacos connection settings, externalized to application.properties.
 *
 * @author charles
 * @date 2024/1/24 20:31
 */
@Component
public class NacosConfiguration {
    private ConfigService configService;

    public ConfigService getConfigService() {
        return configService;
    }

    public void setConfigService(ConfigService configService) {
        this.configService = configService;
    }

    public NacosConfiguration(@Value("${copilotfabric.nacos.server-addr}") String serverAddr,
                              @Value("${copilotfabric.nacos.namespace}") String namespace) {
        try {
            Properties properties = new Properties();
            properties.put(PropertyKeyConst.SERVER_ADDR, serverAddr);
            properties.put(PropertyKeyConst.NAMESPACE, namespace);
            this.configService = NacosFactory.createConfigService(properties);
        } catch (NacosException e) {
            // TODO Auto-generated catch block
            e.printStackTrace();
        }
    }
}
