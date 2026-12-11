package com.makar.gunun.network;

import com.makar.gunun.server.GunServerActions;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraftforge.network.NetworkEvent;

import java.util.function.Supplier;

public final class GunActionPacket {
    public enum Action {
        FIRE,
        RELOAD
    }

    private final Action action;

    public GunActionPacket(Action action) {
        this.action = action;
    }

    public static void encode(GunActionPacket message, FriendlyByteBuf buffer) {
        buffer.writeEnum(message.action);
    }

    public static GunActionPacket decode(FriendlyByteBuf buffer) {
        return new GunActionPacket(buffer.readEnum(Action.class));
    }

    public static void handle(GunActionPacket message, Supplier<NetworkEvent.Context> contextSupplier) {
        NetworkEvent.Context context = contextSupplier.get();
        context.enqueueWork(() -> GunServerActions.handle(context.getSender(), message.action));
        context.setPacketHandled(true);
    }
}
