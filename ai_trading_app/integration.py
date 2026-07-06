"""
Integration Module
Connects the existing AI_mtc_spp1.py trading logic with the new UI.
"""

import sys
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class AIBotIntegrator:
    """
    Integrates the existing AI_mtc_spp1.py trading logic with the new application.
    This preserves the original trading strategy while adding the new UI.
    """
    
    def __init__(self):
        self.original_bot = None
        self.config = {}
        
    def load_original_bot(self, bot_file: str = "AI_mtc_spp1.py") -> bool:
        """
        Load and integrate the original AI trading bot.
        
        Args:
            bot_file: Path to the original AI_mtc_spp1.py file
            
        Returns:
            True if loaded successfully
        """
        try:
            bot_path = Path(bot_file)
            if not bot_path.exists():
                logger.warning(f"Original bot file not found: {bot_file}")
                return False
                
            # Import the original module
            import importlib.util
            spec = importlib.util.spec_from_file_location("original_bot", bot_path)
            if spec and spec.loader:
                original_module = importlib.util.module_from_spec(spec)
                sys.modules['original_bot'] = original_module
                spec.loader.exec_module(original_module)
                
                # Get the main function or class
                if hasattr(original_module, 'main'):
                    self.original_bot = original_module
                    logger.info("Original AI trading bot loaded successfully")
                    return True
                    
        except Exception as e:
            logger.error(f"Failed to load original bot: {e}")
            
        return False
        
    def get_original_functions(self):
        """Get available functions from the original bot."""
        if not self.original_bot:
            return {}
            
        return {
            name: getattr(self.original_bot, name)
            for name in dir(self.original_bot)
            if not name.startswith('_')
        }
        
    def run_with_ui(self, config: dict = None):
        """
        Run the original bot with the new UI integration.
        
        Args:
            config: Optional configuration to pass to the bot
        """
        if not self.original_bot:
            logger.error("Original bot not loaded")
            return
            
        # Here you would integrate the original main() with the UI
        # For now, we'll just document how to do it
        logger.info("To run original bot with UI, call the integrated main function")
        logger.info("Original bot config: %s", config)


def integrate_original_bot(bot_file: str = "AI_mtc_spp1.py") -> AIBotIntegrator:
    """
    Convenience function to integrate the original bot.
    
    Args:
        bot_file: Path to the original AI_mtc_spp1.py file
        
    Returns:
        AIBotIntegrator instance
    """
    integrator = AIBotIntegrator()
    integrator.load_original_bot(bot_file)
    return integrator
