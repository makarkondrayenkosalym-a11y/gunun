package com.makar.gunun.network;

import com.makar.gunun.Gunun;
import net.minecraft.resources.ResourceLocation;
import net.minecraftforge.network.NetworkDirection;
import net.minecraftforge.network.NetworkRegistry;
import net.minecraftforge.network.simple.SimpleChannel;

import java.util.Optional;

public final class ModNetwork {
    private static final String PROTOCOL = "1";
    private static final SimpleChannel CHANNEL = NetworkRegistry.ChannelBuilder
            .named(new ResourceLocation(Gunun.MOD_ID, "main"))
            .networkProtocolVersion(() -> PROTOCOL)
            .clientAcceptedVersions(PROTOCOL::equals)
            .serverAcceptedVersions(PROTOCOL::equals)
            .simpleChannel();

    private static boolean registered;

    private ModNetwork() {
    }

    public static void register() {
        if (registered) {
            return;
        }
        CHANNEL.registerMessage(
                0,
                GunActionPacket.class,
                GunActionPacket::encode,
                GunActionPacket::decode,
                GunActionPacket::handle,
                Optional.of(NetworkDirection.PLAY_TO_SERVER)
        );
        registered = true;
    }

    public static void sendToServer(GunActionPacket.Action action) {
        CHANNEL.sendToServer(new GunActionPacket(action));
    }
}
