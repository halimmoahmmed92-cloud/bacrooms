package backrooms.test.mixin;

import com.mojang.blaze3d.platform.Window;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/** The tests play in a window that is never shown, so that they do not disturb anybody at the computer. */
@Mixin(Window.class)
abstract class HiddenWindowMixin {
    @Redirect(method = "*", at = @At(value = "INVOKE", target = "Lorg/lwjgl/sdl/SDLVideo;SDL_ShowWindow(J)Z"))
    private boolean backrooms$stayHidden(long window) {
        return true;
    }
}
